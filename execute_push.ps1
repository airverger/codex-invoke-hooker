# Codex 命令学习系统 - GitHub 推送脚本 (PowerShell)

$ErrorActionPreference = "Continue"
$projectDir = "D:\code\manager_angent\codex_invoke_hooker"

Set-Location $projectDir

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Codex 命令学习系统 - GitHub 推送" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 1. Git 初始化
Write-Host "`n[1/5] 初始化 Git..." -ForegroundColor Yellow
git init
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Git 初始化完成" -ForegroundColor Green
} else {
    Write-Host "⚠ Git 初始化可能已完成或出错" -ForegroundColor Yellow
}

# 2. 配置 Git 用户
Write-Host "`n[2/5] 配置 Git 用户..." -ForegroundColor Yellow
git config user.email "buend@example.com"
git config user.name "buend"
Write-Host "✓ Git 用户已配置" -ForegroundColor Green

# 3. 添加文件
Write-Host "`n[3/5] 暂存所有文件..." -ForegroundColor Yellow
git add -A
$status = git status --short
$fileCount = ($status | Measure-Object -Line).Lines
Write-Host "✓ 已暂存 $fileCount 个文件" -ForegroundColor Green

# 4. 创建提交
Write-Host "`n[4/5] 创建初始提交..." -ForegroundColor Yellow
git commit -m "Release: Clean up and prepare for GitHub"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ 提交完成" -ForegroundColor Green
} else {
    Write-Host "⚠ 提交可能已存在" -ForegroundColor Yellow
}

# 5. 创建 GitHub 仓库并推送
Write-Host "`n[5/5] 创建 GitHub 仓库并推送..." -ForegroundColor Yellow
gh repo create codex-invoke-hooker `
    --public `
    --source=. `
    --remote=origin `
    --push `
    --description "Codex command learning capture system with deduplication and auto-generated docs"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n========================================" -ForegroundColor Green
    Write-Host "✓ 推送成功！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "`n仓库地址: https://github.com/buend/codex-invoke-hooker" -ForegroundColor Cyan
} else {
    # 可能仓库已存在，尝试直接推送
    Write-Host "`n⚠ 仓库可能已存在，尝试直接推送..." -ForegroundColor Yellow
    git push -u origin main
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n✓ 推送成功！" -ForegroundColor Green
        Write-Host "仓库地址: https://github.com/buend/codex-invoke-hooker" -ForegroundColor Cyan
    } else {
        Write-Host "`n✗ 推送失败" -ForegroundColor Red
    }
}

Write-Host "`n按任意键继续..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
