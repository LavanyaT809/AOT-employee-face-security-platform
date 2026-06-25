$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Assert-NativeCommandSucceeded {
    param([Parameter(Mandatory = $true)][string]$Step)
    if ($LASTEXITCODE -ne 0) {
        throw "$Step failed with exit code $LASTEXITCODE. Resolve the error above, then rerun setup."
    }
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating Python environment..." -ForegroundColor Cyan
    python -m venv .venv
    Assert-NativeCommandSucceeded "Python environment creation"
}

Write-Host "Installing backend dependencies (this can take time)..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" -m pip install -r backend\requirements-dev.txt
Assert-NativeCommandSucceeded "Backend dependency installation"
Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
npm ci
Assert-NativeCommandSucceeded "Frontend dependency installation"

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

$envText = Get-Content ".env" -Raw
if ($envText -match '(?m)^JWT_SECRET=\s*$') {
    $bytes = New-Object byte[] 48
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    $secret = [Convert]::ToBase64String($bytes)
    $envText = $envText -replace '(?m)^JWT_SECRET=\s*$', "JWT_SECRET=$secret"
    Set-Content ".env" $envText -Encoding UTF8
    Write-Host "Generated a private JWT secret in .env." -ForegroundColor Green
}

& ".\.venv\Scripts\python.exe" -m alembic upgrade head
Assert-NativeCommandSucceeded "Database migration"

$createAdmin = Read-Host "Create the first administrator now? (y/n)"
if ($createAdmin -match '^[Yy]') {
    $username = Read-Host "Administrator username"
    $fullName = Read-Host "Administrator full name"
    & ".\.venv\Scripts\python.exe" -m backend.scripts.bootstrap_admin --username $username --full-name $fullName
    Assert-NativeCommandSucceeded "Administrator creation"
}

Write-Host "Setup complete. Run scripts\start_demo.ps1 next." -ForegroundColor Green
