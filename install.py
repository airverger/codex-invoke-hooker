#!/usr/bin/env python3
r"""
Codex 命令学习捕获系统 - 安装脚本
方案 B：安装到目标项目内

用法：
  python install.py <project_path>

示例：
  python install.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
"""

import json
import shutil
import sys
from pathlib import Path


def install(project_path: str) -> bool:
    """安装到目标项目"""
    project_dir = Path(project_path).resolve()

    if not project_dir.exists():
        print(f"✗ 错误：项目路径不存在：{project_dir}")
        return False

    codex_dir = project_dir / ".codex"
    if not codex_dir.exists():
        print(f"✗ 错误：不是 Codex 项目（未找到 .codex 目录）：{codex_dir}")
        return False

    # 目标安装位置
    system_dir = project_dir / ".config" / "codex_invoke_hooker"
    hooks_file = codex_dir / "hooks.json"

    print("=" * 70)
    print("Codex 命令学习捕获系统 - 安装")
    print("=" * 70)
    print(f"\n项目路径：{project_dir}")
    print(f"安装位置：{system_dir}")
    print(f"Hook 配置：{hooks_file}\n")

    # Step 1：复制系统文件
    print("[1/4] 复制系统文件...")
    source_dir = Path(__file__).parent

    if not (source_dir / "capture_hook.py").exists():
        print(f"✗ 错误：未找到源文件：{source_dir / 'capture_hook.py'}")
        return False

    try:
        # 删除旧的安装（如果存在）
        if system_dir.exists():
            print(f"  删除旧的安装：{system_dir}")
            shutil.rmtree(system_dir)

        # 复制整个目录
        system_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source_dir, system_dir, ignore=shutil.ignore_patterns(
            '*.pyc', '__pycache__', '.git', '*.db', 'queue.json'
        ))
        print(f"  ✓ 成功复制到：{system_dir}")
    except Exception as e:
        print(f"✗ 复制失败：{e}")
        return False

    # Step 2：修改 hooks.json
    print("\n[2/4] 修改 hooks.json...")

    if not hooks_file.exists():
        print(f"✗ 错误：hooks.json 不存在：{hooks_file}")
        return False

    try:
        with open(hooks_file, 'r', encoding='utf-8') as f:
            hooks = json.load(f)
    except Exception as e:
        print(f"✗ 读取 hooks.json 失败：{e}")
        return False

    hook_command = f'python "{system_dir / "capture_hook.py"}"'
    hook_entry = {"type": "command", "command": hook_command}

    # 在 4 个事件中追加 hook（避免重复）
    events = ["SessionStart", "PostToolUse", "UserPromptSubmit", "Stop"]
    added_count = 0

    for event in events:
        if event not in hooks.get("hooks", {}):
            print(f"  ⚠ 警告：事件 {event} 不存在，跳过")
            continue

        event_config = hooks["hooks"][event]

        # SessionStart/PostToolUse/UserPromptSubmit 的结构不同
        if event in ["SessionStart", "PostToolUse", "UserPromptSubmit"]:
            if not isinstance(event_config, list):
                print(f"  ⚠ 警告：{event} 配置格式异常，跳过")
                continue

            # 检查是否已经有相同的 hook
            already_exists = any(
                h.get("command", "").endswith("capture_hook.py")
                for cfg in event_config
                for h in (cfg.get("hooks", []) if isinstance(cfg, dict) else [])
            )

            if not already_exists:
                # 在第一个配置项的 hooks 数组中追加
                if event_config and isinstance(event_config[0], dict):
                    if "hooks" not in event_config[0]:
                        event_config[0]["hooks"] = []
                    event_config[0]["hooks"].append(hook_entry)
                    print(f"  ✓ 已添加到 {event}")
                    added_count += 1
            else:
                print(f"  ℹ {event} 已存在 capture_hook.py，跳过")

        elif event == "Stop":
            # Stop 的结构是 [{hooks: [...]}]
            if not isinstance(event_config, list):
                print(f"  ⚠ 警告：{event} 配置格式异常，跳过")
                continue

            if event_config and isinstance(event_config[0], dict):
                if "hooks" not in event_config[0]:
                    event_config[0]["hooks"] = []

                # 检查是否已经存在
                already_exists = any(
                    h.get("command", "").endswith("capture_hook.py")
                    for h in event_config[0]["hooks"]
                )

                if not already_exists:
                    event_config[0]["hooks"].append(hook_entry)
                    print(f"  ✓ 已添加到 {event}")
                    added_count += 1
                else:
                    print(f"  ℹ {event} 已存在 capture_hook.py，跳过")

    if added_count == 0:
        print("  ℹ 未添加任何新 hook（可能已安装）")

    # 写入修改后的 hooks.json
    try:
        with open(hooks_file, 'w', encoding='utf-8') as f:
            json.dump(hooks, f, indent=2, ensure_ascii=False)
        print(f"  ✓ 已更新：{hooks_file}")
    except Exception as e:
        print(f"✗ 写入 hooks.json 失败：{e}")
        return False

    # Step 3：更新 config.toml（如果在项目内则修改路径）
    print("\n[3/4] 更新配置文件...")
    config_file = system_dir / "config.toml"

    if config_file.exists():
        try:
            config_text = config_file.read_text(encoding='utf-8')

            # 更新路径为项目内的相对位置
            output_dir = system_dir / "learned_commands"
            queue_file = system_dir / "queue.json"
            dedup_db = system_dir / "dedup.db"

            config_text = config_text.replace(
                'output_dir = "D:\\\\code\\\\manager_angent\\\\codex_invoke_hooker\\\\learned_commands"',
                f'output_dir = "{str(output_dir).replace(chr(92), chr(92)+chr(92))}"'
            )
            config_text = config_text.replace(
                'queue_file = "D:\\\\code\\\\manager_angent\\\\codex_invoke_hooker\\\\queue.json"',
                f'queue_file = "{str(queue_file).replace(chr(92), chr(92)+chr(92))}"'
            )
            config_text = config_text.replace(
                'dedup_db = "D:\\\\code\\\\manager_angent\\\\codex_invoke_hooker\\\\dedup.db"',
                f'dedup_db = "{str(dedup_db).replace(chr(92), chr(92)+chr(92))}"'
            )

            config_file.write_text(config_text, encoding='utf-8')
            print(f"  ✓ 已更新配置文件路径")
        except Exception as e:
            print(f"  ⚠ 更新配置失败（非关键）：{e}")

    # Step 4：验证安装
    print("\n[4/4] 验证安装...")

    checks = [
        (system_dir / "capture_hook.py", "capture_hook.py"),
        (system_dir / "config.toml", "config.toml"),
        (system_dir / "learned_commands", "learned_commands 目录"),
    ]

    all_ok = True
    for path, name in checks:
        if path.exists():
            print(f"  ✓ {name}")
        else:
            print(f"  ✗ {name} 缺失")
            all_ok = False

    if not all_ok:
        print("\n✗ 安装验证失败")
        return False

    print("\n" + "=" * 70)
    print("✓ 安装成功！")
    print("=" * 70)
    print(f"\n安装位置：{system_dir}")
    print(f"Hook 已添加到：{hooks_file}")
    print("\n⚠ 重要提示：")
    print("  1. 请重启 Codex 会话，使 hooks.json 修改生效")
    print("  2. 重启后，执行命令时系统会自动捕获")
    print("  3. 查看捕获结果：")
    print(f"     - 待处理队列：{system_dir / 'queue.json'}")
    print(f"     - 数据库：{system_dir / 'dedup.db'}")
    print(f"     - 学习文档：{system_dir / 'learned_commands/*.md'}")
    print("\n卸载方法：")
    print(f"  python uninstall.py \"{project_dir}\"")
    print()

    return True


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    project_path = sys.argv[1]
    success = install(project_path)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
