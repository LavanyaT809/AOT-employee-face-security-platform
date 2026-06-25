$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if (-not (Test-Path ".env")) {
    throw "Missing .env. Run scripts\setup_local.ps1 first."
}

$python = Join-Path $Root ".venv\Scripts\python.exe"
$backendCommand = "Set-Location '$Root'; & '$python' -m uvicorn backend.server:app --host 127.0.0.1 --port 8000"
$frontendCommand = "Set-Location '$Root'; npm run dev -- --host 127.0.0.1"

Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $backendCommand
Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $frontendCommand

Write-Host "Backend and frontend are starting in two windows." -ForegroundColor Green
Write-Host "Open http://127.0.0.1:5173/login after a few seconds."
