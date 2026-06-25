$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Run-Step($label, $command) {
    Write-Host "`n$label" -ForegroundColor Cyan
    Invoke-Expression $command
    if ($LASTEXITCODE -ne 0) { throw "$label failed." }
}

Run-Step "Backend tests" ".\.venv\Scripts\python.exe -m pytest"
Run-Step "Dependency consistency" ".\.venv\Scripts\python.exe -m pip check"
Run-Step "Migration consistency" ".\.venv\Scripts\python.exe -m alembic check"
Run-Step "Frontend lint" "npm run lint"
Run-Step "Frontend production build" "npm run build"

Write-Host "`nAll available verification checks passed." -ForegroundColor Green
