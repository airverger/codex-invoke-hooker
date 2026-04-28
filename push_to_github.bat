@echo off
REM Codex 命令学习系统 - GitHub 推送脚本
REM Windows 批处理版本

cd /d "%~dp0"

echo ============================================================
echo Codex 命令学习系统 - GitHub 推送
echo ============================================================

echo.
echo [1/5] 检查 Git...
git --version

echo.
echo [2/5] 初始化仓库...
if not exist .git (
    git init
    echo 仓库已初始化
) else (
    echo 仓库已存在
)

echo.
echo [3/5] 配置 Git 用户...
git config user.email "buend@example.com"
git config user.name "buend"

echo.
echo [4/5] 暂存和提交文件...
git add -A
git commit -m "Clean up and prepare for GitHub release"

echo.
echo [5/5] 创建 GitHub 仓库并推送...
gh repo create codex-invoke-hooker ^
    --description "Codex command learning capture system with deduplication and auto-generated docs" ^
    --public ^
    --source . ^
    --remote origin ^
    --push

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo [OK] 推送成功！
    echo ============================================================
    echo.
    echo 仓库地址: https://github.com/buend/codex-invoke-hooker
) else (
    echo.
    echo [!] 推送可能失败，请检查上述错误信息
)

pause
