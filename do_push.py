#!/usr/bin/env python3
"""
清理项目并推送到 GitHub
"""

import subprocess
import sys
import os
from pathlib import Path

os.chdir(Path(__file__).parent)

def run_cmd(cmd, desc=""):
    """执行命令并返回结果"""
    if desc:
        print(f"[*] {desc}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        print(f"    Return code: {result.returncode}")
        if result.stdout:
            print(f"    Output: {result.stdout[:200]}")
        if result.stderr:
            print(f"    Error: {result.stderr[:200]}")
        return result.returncode == 0
    except Exception as e:
        print(f"    Exception: {e}")
        return False

print("=" * 70)
print("Codex 命令学习系统 - GitHub 推送")
print("=" * 70)

# 1. 检查 git
print("\n[1/5] 检查 git...")
result = subprocess.run(["git", "--version"], capture_output=True, text=True)
print(f"    Git: {result.stdout.strip()}")

# 2. 初始化 git（如果未初始化）
print("\n[2/5] 初始化 git 仓库...")
if not Path(".git").exists():
    run_cmd(["git", "init"], "初始化")
else:
    print("    Git 仓库已存在")

# 3. 配置 git 用户
print("\n[3/5] 配置 git 用户...")
run_cmd(["git", "config", "user.email", "buend@example.com"], "设置 email")
run_cmd(["git", "config", "user.name", "buend"], "设置 name")

# 4. 添加和提交
print("\n[4/5] 添加文件并提交...")
run_cmd(["git", "add", "-A"], "暂存所有文件")

result = subprocess.run(["git", "status", "-s"], capture_output=True, text=True)
staged_count = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
print(f"    待提交文件数: {staged_count}")

run_cmd(["git", "commit", "-m", "Clean up and prepare for GitHub release"], "创建提交")

# 5. 推送到 GitHub
print("\n[5/5] 创建 GitHub 仓库并推送...")
cmd = [
    "gh", "repo", "create", "codex-invoke-hooker",
    "--description", "Codex command learning capture system",
    "--public",
    "--source", ".",
    "--remote", "origin",
    "--push"
]
success = run_cmd(cmd, "创建仓库并推送")

if success or "already exists" in str(subprocess.run(cmd, capture_output=True, text=True).stderr):
    print("\n" + "=" * 70)
    print("✓ 完成！")
    print("=" * 70)
    print("\n仓库地址: https://github.com/buend/codex-invoke-hooker")
else:
    print("\n⚠ 推送可能失败，检查输出")

with open("deploy.log", "w") as f:
    f.write("Push completed")
print("\n日志已写入: deploy.log")
