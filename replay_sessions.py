"""
replay_sessions.py — 解析历史 JSONL 会话文件，批量提取命令并写入去重数据库和队列

用途：在 hook 系统部署之前，用已有的历史会话做 mock 测试，验证捕获逻辑正确性。

用法：
    python replay_sessions.py <sessions_dir> [--dry-run]

示例：
    python replay_sessions.py "D:/Users/buend/Documents/Embarcadero/Studio/Projects/delphi/ProjectBrower/.codex/sessions" --dry-run
"""

import argparse
import json
import sys
from pathlib import Path

# 引入 capture_hook 的核心函数
_THIS = Path(__file__).parent
sys.path.insert(0, str(_THIS))

from capture_hook import (
    load_config,
    init_db,
    check_and_record,
    append_queue,
    parse_post_tool_use,
    MD_FILE_MAP,
)
from datetime import timezone
from datetime import datetime


def iter_jsonl(path: Path):
    """逐行解析 JSONL 文件，跳过空行和解析失败的行。"""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def extract_events(jsonl_path: Path) -> list[dict]:
    """
    从单个 JSONL 文件提取所有可捕获的事件，转换为 PostToolUse payload 格式。

    JSONL 中的相关事件类型：
    - event_msg / tool_call_start  → Bash 命令
    - event_msg / mcp_tool_call_end → MCP 工具调用
    - event_msg / user_message      → UserPromptSubmit（技能关键词）
    """
    events = []
    for record in iter_jsonl(jsonl_path):
        ts = record.get("timestamp", "")
        payload = record.get("payload", {})
        event_type = payload.get("type", "")

        # Bash 命令：从 tool_call 类型事件中提取
        if event_type in ("tool_call_start", "tool_call"):
            # 结构: payload.name / payload.input / payload.call
            name = payload.get("name") or payload.get("call", {}).get("name", "")
            inp = payload.get("input") or payload.get("call", {}).get("input", {}) or {}
            if name == "shell" or name == "bash":
                # codex 原生 shell 工具
                cmd = inp.get("command", "") or inp.get("cmd", "")
                if cmd:
                    events.append({
                        "hook": "PostToolUse",
                        "tool_name": "Bash",
                        "tool_input": {"command": cmd},
                        "_ts": ts,
                    })

        # MCP 工具调用
        elif event_type in ("mcp_tool_call_end", "mcp_tool_call_start"):
            invocation = payload.get("invocation", {})
            server = invocation.get("server", "")
            tool = invocation.get("tool", "")
            arguments = invocation.get("arguments", {})
            if server and tool:
                # 重建为 mcp__server__tool 格式（与 hook 一致）
                tool_name = f"mcp__{server}__{tool}"
                events.append({
                    "hook": "PostToolUse",
                    "tool_name": tool_name,
                    "tool_input": arguments,
                    "_ts": ts,
                })

        # 用户输入（技能关键词检测）
        elif event_type == "user_message":
            msg = payload.get("message", "")
            if msg:
                events.append({
                    "hook": "UserPromptSubmit",
                    "input": msg,
                    "_ts": ts,
                })

    return events


def replay(sessions_dir: str, dry_run: bool = False):
    root = Path(sessions_dir)
    jsonl_files = sorted(root.rglob("*.jsonl"))

    if not jsonl_files:
        print(f"未找到 JSONL 文件：{root}")
        return

    print(f"发现 {len(jsonl_files)} 个会话文件，开始解析...\n")

    cfg = load_config()
    conn = init_db(cfg["dedup_db"]) if not dry_run else None

    total_events = 0
    new_entries = 0
    dup_entries = 0

    for jf in jsonl_files:
        events = extract_events(jf)
        if not events:
            continue

        print(f"  [{jf.name}] {len(events)} 个事件")

        for ev in events:
            hook = ev.get("hook", "")
            entry = None

            if hook == "PostToolUse":
                entry = parse_post_tool_use(ev, cfg["output_dir"])
            elif hook == "UserPromptSubmit":
                from capture_hook import parse_user_prompt_submit
                entry = parse_user_prompt_submit(ev)

            if not entry:
                continue

            total_events += 1

            if dry_run:
                print(f"    [dry-run] {entry['dedup_key']}")
                new_entries += 1
                continue

            is_new = check_and_record(conn, entry)
            if is_new:
                append_queue(cfg["queue_file"], entry)
                print(f"    [新] {entry['dedup_key']}")
                new_entries += 1
            else:
                dup_entries += 1

    if conn:
        conn.close()

    print(f"\n解析完成：")
    print(f"  总事件数：{total_events}")
    print(f"  新命令模式：{new_entries}")
    if not dry_run:
        print(f"  重复跳过：{dup_entries}")
        print(f"  队列文件：{cfg['queue_file']}")
        print(f"  去重数据库：{cfg['dedup_db']}")


def main():
    parser = argparse.ArgumentParser(description="解析历史 Codex 会话，提取命令模式")
    parser.add_argument("sessions_dir", help="会话 JSONL 文件目录（递归扫描）")
    parser.add_argument("--dry-run", action="store_true", help="只打印，不写入数据库和队列")
    args = parser.parse_args()
    replay(args.sessions_dir, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
