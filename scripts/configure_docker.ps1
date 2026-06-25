$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$EnvPath = Join-Path $Root ".env"

if (-not (Test-Path $EnvPath)) {
    throw "Missing .env. Run scripts\setup_local.ps1 first."
}

$envText = Get-Content $EnvPath -Raw
$hasPassword = $envText -match '(?m)^POSTGRES_PASSWORD=.+$'

if (-not $hasPassword) {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    $password = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')

    if ($envText -match '(?m)^POSTGRES_PASSWORD=\s*$') {
        $envText = $envText -replace '(?m)^POSTGRES_PASSWORD=\s*$', "POSTGRES_PASSWORD=$password"
    } else {
        $envText = $envText.TrimEnd() + "`r`nPOSTGRES_PASSWORD=$password`r`n"
    }
    Set-Content $EnvPath $envText -Encoding UTF8
    Write-Host "Generated a private PostgreSQL password in .env." -ForegroundColor Green
} else {
    Write-Host "PostgreSQL password is already configured in .env." -ForegroundColor Green
}

Write-Host "Docker secrets are configured. Do not commit or share .env." -ForegroundColor Green
