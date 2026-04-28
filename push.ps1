cd "D:\code\manager_angent\codex_invoke_hooker"

Write-Host "Codex Push to GitHub" -ForegroundColor Cyan
Write-Host "===================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/5] Git Init" -ForegroundColor Yellow
git init

Write-Host "[2/5] Config" -ForegroundColor Yellow
git config user.email "buend@example.com"
git config user.name "buend"

Write-Host "[3/5] Add Files" -ForegroundColor Yellow
git add -A

Write-Host "[4/5] Commit" -ForegroundColor Yellow
git commit -m "Release: Clean up and prepare for GitHub"

Write-Host "[5/5] Create Repo and Push" -ForegroundColor Yellow
gh repo create codex-invoke-hooker --public --source=. --remote=origin --push --description "Codex command learning capture system with deduplication and auto-generated docs"

Write-Host ""
Write-Host "Repository: https://github.com/buend/codex-invoke-hooker" -ForegroundColor Green
