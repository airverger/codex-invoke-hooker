#!/usr/bin/env python3
"""
手动触发 codex_invoke_hooker 系统
模拟不同的 hook 事件进行测试
"""

import json
import subprocess
import sys
from pathlib import Path

# ProjectBrower 安装路径
PROJECTBROWSER_HOOKER = Path("D:/Users/buend/Documents/Embarcadero/Studio/Projects/delphi/ProjectBrower/.config/codex_invoke_hooker")
HOOK_SCRIPT = PROJECTBROWSER_HOOKER / "capture_hook.py"

def trigger_post_tool_use(tool_name, command, cmd_type="bash"):
    """模拟 PostToolUse 事件"""
    payload = {
        "hook": "PostToolUse",
        "tool_name": tool_name,
        "tool_input": {"command": command},
        "tool_response": {"output": "success", "exit_code": 0}
    }

    print(f"\n[PostToolUse] {cmd_type}::{command[:50]}")
    print(f"Payload: {json.dumps(payload)[:100]}...")

    result = subprocess.run(
        ["python", str(HOOK_SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=str(HOOK_SCRIPT.parent)
    )

    if result.returncode != 0:
        print(f"✗ 执行失败: {result.stderr[:200]}")
        return False

    print(f"✓ Hook 执行完成")
    return True

def check_results():
    """检查生成的文件"""
    print("\n" + "="*70)
    print("检查结果")
    print("="*70)

    queue_file = PROJECTBROWSER_HOOKER / "queue.json"
    db_file = PROJECTBROWSER_HOOKER / "dedup.db"

    if queue_file.exists():
        content = json.loads(queue_file.read_text())
        print(f"\n✓ queue.json 已生成 ({len(content)} 条记录)")
        for i, item in enumerate(content[:3], 1):
            print(f"  [{i}] {item.get('dedup_key')}")
        if len(content) > 3:
            print(f"  ... 还有 {len(content)-3} 条")
    else:
        print("\n✗ queue.json 未生成")

    if db_file.exists():
        print(f"✓ dedup.db 已生成 ({db_file.stat().st_size} bytes)")
    else:
        print("✗ dedup.db 未生成")

def main():
    print("="*70)
    print("codex_invoke_hooker 手动触发测试")
    print("="*70)

    # 检查脚本
    if not HOOK_SCRIPT.exists():
        print(f"✗ Hook 脚本不存在: {HOOK_SCRIPT}")
        return False

    print(f"✓ Hook 脚本: {HOOK_SCRIPT}")

    # 触发 PostToolUse 事件
    print("\n[触发测试事件]")

    trigger_post_tool_use(
        "Bash",
        "Get-Content README.md -Raw",
        "PowerShell (via Bash)"
    )

    trigger_post_tool_use(
        "Bash",
        "rg --version -l",
        "bash"
    )

    trigger_post_tool_use(
        "Bash",
        "python --version -c",
        "python"
    )

    trigger_post_tool_use(
        "mcp__obsidian-mcp-search-contents",
        {"query": "test", "limit": 5},
        "mcp"
    )

    trigger_post_tool_use(
        "mcp__obsidian-mcp-search-contents",
        {"query": "hook system"},
        "mcp"
    )

    # 检查结果
    check_results()

    print("\n" + "="*70)
    print("当队列达到 5 条时，下次 UserPromptSubmit 事件会注入处理指令")
    print("Codex 将自动生成学习说明并写入 .md 文件")
    print("="*70)

if __name__ == "__main__":
    main()
