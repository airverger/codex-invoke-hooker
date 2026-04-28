#!/usr/bin/env python3
"""
Codex 命令学习捕获系统 - 卸载脚本

用法：
  python uninstall.py <project_path>

示例：
  python uninstall.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
"""

import json
import shutil
import sys
from pathlib import Path


def uninstall(project_path: str) -> bool:
    """从目标项目卸载"""
    project_dir = Path(project_path).resolve()

    if not project_dir.exists():
        print(f"✗ 错误：项目路径不存在：{project_dir}")
        return False

    codex_dir = project_dir / ".codex"
    if not codex_dir.exists():
        print(f"✗ 错误：不是 Codex 项目（未找到 .codex 目录）：{codex_dir}")
        return False

    # 卸载位置
    system_dir = project_dir / ".config" / "codex_invoke_hooker"
    hooks_file = codex_dir / "hooks.json"

    print("=" * 70)
    print("Codex 命令学习捕获系统 - 卸载")
    print("=" * 70)
    print(f"\n项目路径：{project_dir}")
    print(f"卸载位置：{system_dir}")
    print(f"Hook 配置：{hooks_file}\n")

    # Step 1：删除系统文件
    print("[1/2] 删除系统文件...")

    if system_dir.exists():
        try:
            # 备份学习文档（可选）
            learned_docs = system_dir / "learned_commands"
            backup_dir = project_dir / ".config" / "learned_commands_backup"

            if learned_docs.exists():
                print(f"  备份学习文档到：{backup_dir}")
                if backup_dir.exists():
                    shutil.rmtree(backup_dir)
                shutil.copytree(learned_docs, backup_dir)
                print(f"  ✓ 学习文档已备份（可选恢复）")

            # 删除系统目录
            shutil.rmtree(system_dir)
            print(f"  ✓ 已删除：{system_dir}")
        except Exception as e:
            print(f"✗ 删除失败：{e}")
            return False
    else:
        print(f"  ℹ 系统目录不存在，跳过")

    # Step 2：修改 hooks.json
    print("\n[2/2] 修改 hooks.json...")

    if not hooks_file.exists():
        print(f"✗ 错误：hooks.json 不存在：{hooks_file}")
        return False

    try:
        with open(hooks_file, 'r', encoding='utf-8') as f:
            hooks = json.load(f)
    except Exception as e:
        print(f"✗ 读取 hooks.json 失败：{e}")
        return False

    removed_count = 0

    # 从 4 个事件中移除 capture_hook.py
    events = ["SessionStart", "PostToolUse", "UserPromptSubmit", "Stop"]

    for event in events:
        if event not in hooks.get("hooks", {}):
            continue

        event_config = hooks["hooks"][event]

        if event in ["SessionStart", "PostToolUse", "UserPromptSubmit"]:
            if not isinstance(event_config, list):
                continue

            for cfg in event_config:
                if isinstance(cfg, dict) and "hooks" in cfg:
                    original_count = len(cfg["hooks"])
                    cfg["hooks"] = [
                        h for h in cfg["hooks"]
                        if not h.get("command", "").endswith("capture_hook.py")
                    ]
                    if len(cfg["hooks"]) < original_count:
                        print(f"  ✓ 已从 {event} 移除 capture_hook.py")
                        removed_count += 1

        elif event == "Stop":
            if not isinstance(event_config, list):
                continue

            if event_config and isinstance(event_config[0], dict):
                if "hooks" in event_config[0]:
                    original_count = len(event_config[0]["hooks"])
                    event_config[0]["hooks"] = [
                        h for h in event_config[0]["hooks"]
                        if not h.get("command", "").endswith("capture_hook.py")
                    ]
                    if len(event_config[0]["hooks"]) < original_count:
                        print(f"  ✓ 已从 {event} 移除 capture_hook.py")
                        removed_count += 1

    if removed_count == 0:
        print("  ℹ 未找到 capture_hook.py hook（可能已卸载）")

    # 写入修改后的 hooks.json
    try:
        with open(hooks_file, 'w', encoding='utf-8') as f:
            json.dump(hooks, f, indent=2, ensure_ascii=False)
        print(f"  ✓ 已更新：{hooks_file}")
    except Exception as e:
        print(f"✗ 写入 hooks.json 失败：{e}")
        return False

    print("\n" + "=" * 70)
    print("✓ 卸载成功！")
    print("=" * 70)
    print("\n⚠ 重要提示：")
    print("  1. 请重启 Codex 会话，使 hooks.json 修改生效")
    print("  2. 学习文档已备份，可在以下位置找到：")
    print(f"     {project_dir / '.config' / 'learned_commands_backup'}")
    print("  3. 如需重新安装：")
    print(f"     python install.py \"{project_dir}\"")
    print()

    return True


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    project_path = sys.argv[1]
    success = uninstall(project_path)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
