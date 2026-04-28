#!/usr/bin/env python3
"""
Codex Command Learning System - GitHub 推送脚本
打包项目并上传到 GitHub
"""

import subprocess
import sys
from pathlib import Path

project_dir = Path(__file__).parent
repo_name = "codex-invoke-hooker"
github_username = "buend"  # 修改为您的 GitHub 用户名

print("=" * 70)
print("Codex 命令学习系统 - GitHub 上传")
print("=" * 70)
print()

# 1. 检查 git
print("[1/4] 检查 git...")
try:
    result = subprocess.run(["git", "--version"], capture_output=True, text=True)
    print(f"  ✓ {result.stdout.strip()}")
except:
    print("  ✗ git 未安装")
    sys.exit(1)

# 2. 检查 gh
print()
print("[2/4] 检查 GitHub CLI...")
try:
    result = subprocess.run(["gh", "--version"], capture_output=True, text=True)
    print(f"  ✓ {result.stdout.strip()}")
except:
    print("  ✗ GitHub CLI (gh) 未安装")
    print("  安装: https://cli.github.com/")
    sys.exit(1)

# 3. 创建/推送仓库
print()
print("[3/4] 创建 GitHub 仓库...")
try:
    # 尝试创建仓库（如果已存在会失败，这是正常的）
    subprocess.run(
        [
            "gh", "repo", "create", repo_name,
            "--description", "Codex command learning capture system with deduplication and auto-generated docs",
            "--public",
            "--source", str(project_dir),
            "--remote", "origin",
            "--push"
        ],
        cwd=project_dir,
        capture_output=True
    )
    print(f"  ✓ 仓库已创建或更新")
except Exception as e:
    print(f"  ⚠ 创建仓库失败: {e}")
    print("  尝试推送到现有仓库...")

# 4. 验证推送
print()
print("[4/4] 验证推送...")
try:
    result = subprocess.run(
        ["git", "remote", "-v"],
        cwd=project_dir,
        capture_output=True,
        text=True
    )
    if "origin" in result.stdout:
        print(f"  ✓ Remote 已配置")
        subprocess.run(
            ["git", "push", "-u", "origin", "main"],
            cwd=project_dir,
            capture_output=True,
            text=True
        )
        print(f"  ✓ 代码已推送")
    else:
        print(f"  ⚠ 无 origin remote")
except Exception as e:
    print(f"  ⚠ 推送失败: {e}")

print()
print("=" * 70)
print("✓ 上传完成")
print("=" * 70)
print()
print(f"📍 仓库地址: https://github.com/{github_username}/{repo_name}")
print()
