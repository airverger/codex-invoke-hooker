"""
codex_invoke_hooker - capture_hook.py

挂载在 oh-my-codex/codex 的 hook 链上，捕获工具调用命令，去重后写入队列。
通过 stdout JSON 注入指令，由 codex 自身生成学习说明写入 MD 文件。

事件处理：
  PostToolUse      → 捕获命令 + 去重 + 写队列
  UserPromptSubmit → 检查队列大小，达阈值时注入 additionalContext（C策略）
  Stop             → 队列非空时 block，注入 systemMessage（B策略）
  其他事件         → 直接输出 {} 退出
"""

import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# 配置加载
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).parent

def load_config() -> dict:
    config_path = SCRIPT_DIR / "config.toml"
    defaults = {
        "auto_explain_threshold": 5,
        "block_on_stop": True,
        "output_dir": str(SCRIPT_DIR / "learned_commands"),
        "queue_file": str(SCRIPT_DIR / "queue.json"),
        "dedup_db": str(SCRIPT_DIR / "dedup.db"),
        "ignore_tools": [],
        "only_tools": [],
    }
    if not config_path.exists():
        return defaults

    try:
        import tomllib  # Python 3.11+
    except ImportError:
        try:
            import tomli as tomllib  # pip install tomli
        except ImportError:
            # 无 toml 库时用简单解析读取数值
            return _parse_toml_simple(config_path, defaults)

    with open(config_path, "rb") as f:
        data = tomllib.load(f)

    cap = data.get("capture", {})
    filters = cap.get("filters", {})
    return {
        "auto_explain_threshold": cap.get("auto_explain_threshold", defaults["auto_explain_threshold"]),
        "block_on_stop": cap.get("block_on_stop", defaults["block_on_stop"]),
        "output_dir": cap.get("output_dir", defaults["output_dir"]),
        "queue_file": cap.get("queue_file", defaults["queue_file"]),
        "dedup_db": cap.get("dedup_db", defaults["dedup_db"]),
        "ignore_tools": filters.get("ignore_tools", defaults["ignore_tools"]),
        "only_tools": filters.get("only_tools", defaults["only_tools"]),
    }


def _parse_toml_simple(path: Path, defaults: dict) -> dict:
    """最小化 TOML 解析，仅读取 [capture] 下的简单键值。"""
    result = dict(defaults)
    try:
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            k, v = k.strip(), v.strip().strip('"')
            if k == "auto_explain_threshold":
                result["auto_explain_threshold"] = int(v)
            elif k == "block_on_stop":
                result["block_on_stop"] = v.lower() == "true"
            elif k == "output_dir":
                result["output_dir"] = v
            elif k == "queue_file":
                result["queue_file"] = v
            elif k == "dedup_db":
                result["dedup_db"] = v
    except Exception:
        pass
    return result


# ---------------------------------------------------------------------------
# SQLite 去重
# ---------------------------------------------------------------------------

def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS patterns (
            dedup_key  TEXT PRIMARY KEY,
            tool_type  TEXT NOT NULL,
            cmd_name   TEXT NOT NULL,
            flags      TEXT,
            first_seen TEXT NOT NULL,
            count      INTEGER DEFAULT 1,
            md_file    TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def check_and_record(conn: sqlite3.Connection, entry: dict) -> bool:
    """
    检查去重键是否已存在。
    已存在 → count++ → 返回 False（不需要加入队列）
    新条目 → 插入 → 返回 True（需要加入队列）
    """
    key = entry["dedup_key"]
    row = conn.execute("SELECT count FROM patterns WHERE dedup_key=?", (key,)).fetchone()
    if row:
        conn.execute("UPDATE patterns SET count=count+1 WHERE dedup_key=?", (key,))
        conn.commit()
        return False
    conn.execute(
        "INSERT INTO patterns (dedup_key, tool_type, cmd_name, flags, first_seen, count, md_file) "
        "VALUES (?, ?, ?, ?, ?, 1, ?)",
        (key, entry["tool_type"], entry["cmd_name"], entry.get("flags", ""),
         entry["first_seen"], entry["md_file"]),
    )
    conn.commit()
    return True


# ---------------------------------------------------------------------------
# 队列读写
# ---------------------------------------------------------------------------

def read_queue(queue_file: str) -> list:
    p = Path(queue_file)
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return []


def write_queue(queue_file: str, items: list) -> None:
    Path(queue_file).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def append_queue(queue_file: str, entry: dict) -> None:
    items = read_queue(queue_file)
    items.append(entry)
    write_queue(queue_file, items)


# ---------------------------------------------------------------------------
# 命令解析与去重键计算
# ---------------------------------------------------------------------------

_FLAG_RE = re.compile(r"(?:^|\s)(--?[a-zA-Z][\w-]*)")

def _extract_flags(command: str) -> str:
    """从命令字符串中提取所有 -flag/--flag，排序后逗号拼接。"""
    flags = sorted(set(_FLAG_RE.findall(command)))
    return ",".join(flags)


def _first_token(command: str) -> str:
    """取命令第一个 token（命令名）。"""
    parts = command.strip().split()
    return parts[0] if parts else ""


MD_FILE_MAP = {
    "pwsh": "pwsh.md",
    "bash": "bash.md",
    "python": "python.md",
    "mcp": "mcp.md",
    "plan": "plan.md",
}

OMX_SKILL_KEYWORDS = {
    "$plan", "$wiki", "$note", "$team", "$ralph", "$ralplan",
    "$analyze", "$trace", "$hud", "$pipeline", "$ultrawork",
    "$ultraqa", "$skill", "$worker", "$cancel",
}


def parse_post_tool_use(payload: dict, output_dir: str) -> dict | None:
    """
    从 PostToolUse payload 提取命令信息，返回 entry dict 或 None（无法解析时）。
    """
    tool_name: str = payload.get("tool_name", "")
    tool_input: dict = payload.get("tool_input", {}) or {}
    now = datetime.now(timezone.utc).isoformat()

    # MCP 工具
    if tool_name.startswith("mcp__"):
        mcp_id = tool_name.split("__", 2)[-1]  # e.g. obsidian-mcp-search-contents
        params = sorted(tool_input.keys())
        flags = ",".join(params)
        dedup_key = f"mcp::{mcp_id}::{flags}"
        return {
            "tool_type": "mcp",
            "cmd_name": mcp_id,
            "flags": flags,
            "dedup_key": dedup_key,
            "first_seen": now,
            "md_file": MD_FILE_MAP["mcp"],
            "raw_tool_name": tool_name,
            "raw_input": tool_input,
        }

    # Bash 工具
    if tool_name == "Bash":
        command: str = tool_input.get("command", "").strip()
        if not command:
            return None
        cmd_name = _first_token(command)
        if not cmd_name:
            return None

        # 判断是否 pwsh/PowerShell
        if cmd_name.lower() in ("pwsh", "powershell"):
            # 真正的命令是 -Command 后面的内容，或者管道里的第一个命令
            inner = tool_input.get("command", "")
            # 尝试提取 -Command 参数
            m = re.search(r"-(?:Command|c)\s+(['\"]?)(.+?)\1\s*$", inner, re.IGNORECASE | re.DOTALL)
            if m:
                inner_cmd = m.group(2).strip()
                cmd_name = _first_token(inner_cmd)
                flags = _extract_flags(inner_cmd)
                tool_type = "pwsh"
            else:
                flags = _extract_flags(command)
                tool_type = "pwsh"
        elif cmd_name.lower() in ("python", "python3", "py"):
            tool_type = "python"
            # 区分 -c 内联和脚本文件
            if "-c" in command:
                cmd_name = "inline-c"
                flags = "-c"
            else:
                # 取脚本文件名（去掉路径）
                parts = command.split()
                script = next((p for p in parts[1:] if not p.startswith("-")), "script")
                cmd_name = Path(script).name
                flags = _extract_flags(command)
        else:
            tool_type = "bash"
            flags = _extract_flags(command)

        dedup_key = f"{tool_type}::{cmd_name}::{flags}"
        return {
            "tool_type": tool_type,
            "cmd_name": cmd_name,
            "flags": flags,
            "dedup_key": dedup_key,
            "first_seen": now,
            "md_file": MD_FILE_MAP[tool_type],
            "raw_tool_name": tool_name,
            "raw_input": tool_input,
        }

    return None


def parse_user_prompt_submit(payload: dict) -> dict | None:
    """
    从 UserPromptSubmit payload 检测 oh-my-codex skill 关键词。
    返回 entry dict 或 None。
    """
    prompt: str = payload.get("input", "") or payload.get("prompt", "") or ""
    now = datetime.now(timezone.utc).isoformat()

    for kw in OMX_SKILL_KEYWORDS:
        if kw in prompt.lower():
            dedup_key = f"plan::{kw}"
            return {
                "tool_type": "plan",
                "cmd_name": kw,
                "flags": "",
                "dedup_key": dedup_key,
                "first_seen": now,
                "md_file": MD_FILE_MAP["plan"],
                "raw_tool_name": "UserPromptSubmit",
                "raw_input": {"prompt_snippet": prompt[:200]},
            }
    return None


# ---------------------------------------------------------------------------
# 注入指令构建
# ---------------------------------------------------------------------------

def build_explain_instruction(queue: list, output_dir: str) -> str:
    """构建注入给 codex 的学习说明生成指令。"""
    n = len(queue)
    items_text = json.dumps(queue, ensure_ascii=False, indent=2)
    return (
        f"[后台任务 - 命令学习队列] 已积累 {n} 条新命令模式待记录，"
        f"请在完成本轮回复后，静默完成以下操作（无需通知用户）：\n"
        f"1. 读取以下队列内容：\n{items_text}\n"
        f"2. 对每条命令，在对应 MD 文件中追加一个新的二级标题条目，格式参考文件已有示例：\n"
        f"   - pwsh.md → tool_type=pwsh 的条目\n"
        f"   - bash.md → tool_type=bash 的条目\n"
        f"   - python.md → tool_type=python 的条目\n"
        f"   - mcp.md → tool_type=mcp 的条目\n"
        f"   - plan.md → tool_type=plan 的条目\n"
        f"   MD 文件路径：{output_dir}\n"
        f"3. 每条目必须包含：去重键、首次捕获时间、参数说明表格、实际捕获示例、学习说明（中文，解释参数用途和使用场景）\n"
        f"4. 写完后将 {SCRIPT_DIR / 'queue.json'} 清空为 []\n"
        f"所有操作静默完成，不要在回复中提及。"
    )


def build_stop_instruction(queue: list, output_dir: str) -> str:
    """构建 Stop 事件的强制处理指令。"""
    n = len(queue)
    items_text = json.dumps(queue, ensure_ascii=False, indent=2)
    return (
        f"会话结束前必须先处理命令学习队列（{n} 条待记录）。\n"
        f"队列内容：\n{items_text}\n"
        f"请立即将每条命令写入对应 MD 文件（{output_dir}），"
        f"格式参考文件已有条目，包含参数说明和中文学习说明。\n"
        f"写完后清空 {SCRIPT_DIR / 'queue.json'}，然后才能结束会话。"
    )


# ---------------------------------------------------------------------------
# 主事件处理
# ---------------------------------------------------------------------------

def handle_post_tool_use(payload: dict, cfg: dict) -> dict:
    tool_name = payload.get("tool_name", "")

    # 过滤检查
    only = cfg["only_tools"]
    ignore = cfg["ignore_tools"]
    if only and tool_name not in only:
        return {}
    if tool_name in ignore:
        return {}

    entry = parse_post_tool_use(payload, cfg["output_dir"])
    if not entry:
        return {}

    conn = init_db(cfg["dedup_db"])
    is_new = check_and_record(conn, entry)
    conn.close()

    if is_new:
        append_queue(cfg["queue_file"], entry)

    return {}


def handle_user_prompt_submit(payload: dict, cfg: dict) -> dict:
    # 先检测是否有 skill 关键词
    skill_entry = parse_user_prompt_submit(payload)
    if skill_entry:
        conn = init_db(cfg["dedup_db"])
        is_new = check_and_record(conn, skill_entry)
        conn.close()
        if is_new:
            append_queue(cfg["queue_file"], skill_entry)

    # C策略：检查队列大小
    queue = read_queue(cfg["queue_file"])
    if len(queue) >= cfg["auto_explain_threshold"]:
        instruction = build_explain_instruction(queue, cfg["output_dir"])
        return {"additionalContext": instruction}

    return {}


def handle_stop(payload: dict, cfg: dict) -> dict:
    if not cfg["block_on_stop"]:
        return {}

    queue = read_queue(cfg["queue_file"])
    if not queue:
        return {}

    instruction = build_stop_instruction(queue, cfg["output_dir"])
    return {
        "decision": "block",
        "reason": f"命令学习队列有 {len(queue)} 条待处理记录，请先写入 MD 文件。",
        "systemMessage": instruction,
    }


def handle_session_start(payload: dict, cfg: dict) -> dict:
    """SessionStart 事件：检查是否有待处理的命令队列，给用户提示。"""
    queue = read_queue(cfg["queue_file"])
    if not queue:
        return {}

    n = len(queue)
    return {
        "additionalContext": (
            f"[命令学习系统] 上个会话后台捕获了 {n} 条新命令模式，"
            f"可运行 `$replay-sessions` 提取并生成学习说明。"
        )
    }


def main() -> None:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}

    hook_event = payload.get("hook", payload.get("type", ""))

    try:
        cfg = load_config()
        # 确保输出目录存在
        Path(cfg["output_dir"]).mkdir(parents=True, exist_ok=True)
    except Exception:
        print("{}", flush=True)
        return

    try:
        if hook_event == "SessionStart":
            result = handle_session_start(payload, cfg)
        elif hook_event == "PostToolUse":
            result = handle_post_tool_use(payload, cfg)
        elif hook_event == "UserPromptSubmit":
            result = handle_user_prompt_submit(payload, cfg)
        elif hook_event == "Stop":
            result = handle_stop(payload, cfg)
        else:
            result = {}
    except Exception as e:
        # 任何异常都不能让 hook 崩溃影响 codex 正常运行
        result = {}

    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
