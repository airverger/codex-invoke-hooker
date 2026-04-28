# Install codex_invoke_hooker to ProjectBrower
$sourceDir = "D:\code\manager_angent\codex_invoke_hooker"
$targetDir = "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker"

Write-Host "Installing codex_invoke_hooker to ProjectBrower..."
Write-Host "Source: $sourceDir"
Write-Host "Target: $targetDir"

# Create target directory
New-Item -ItemType Directory -Path $targetDir -Force | Out-Null

# Copy files
Copy-Item "$sourceDir\capture_hook.py" "$targetDir\capture_hook.py" -Force
Copy-Item "$sourceDir\config.toml" "$targetDir\config.toml" -Force
Copy-Item "$sourceDir\learned_commands" "$targetDir\learned_commands" -Recurse -Force

Write-Host "Installation complete!"
Write-Host "Installed to: $targetDir"
Get-ChildItem -Path $targetDir -Recurse | ForEach-Object { Write-Host "  ✓ $($_.FullName)" }
