# Pushes this project to a GitHub repo you've already created (empty, no README).
# Usage:  .\push_to_github.ps1 https://github.com/<username>/<repo>.git
param([string]$RepoUrl = "")
$ErrorActionPreference = "Stop"

if (-not $RepoUrl) {
  $RepoUrl = Read-Host "Paste your GitHub repo URL (https://github.com/<user>/<repo>.git)"
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Error "git is not installed. Get it from https://git-scm.com/downloads"
}

Set-Location $PSScriptRoot

if (-not (Test-Path ".git")) { git init }
git add .
git commit -m "Country Explorer Streamlit app"
git branch -M main

git remote get-url origin 2>$null
if ($LASTEXITCODE -eq 0) { git remote set-url origin $RepoUrl } else { git remote add origin $RepoUrl }

git push -u origin main

Write-Host ""
Write-Host "Done. Now go to https://share.streamlit.io -> Create app"
Write-Host "  Repo: $RepoUrl | Branch: main | Main file: app.py"
