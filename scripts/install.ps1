# Install dependencies for Wind Site Manager Ops on Windows.
# Requires: Python 3.11+, Node 20+, Docker Desktop (optional for compose).

param(
    [switch]$NoFrontend,
    [switch]$NoPlaywright
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
Write-Host "Wind Site Manager Ops install — root: $root" -ForegroundColor Cyan

# 1) Backend venv
Push-Location (Join-Path $root "backend")
try {
    if (-not (Test-Path ".venv")) {
        Write-Host "Creating Python virtualenv .venv" -ForegroundColor Yellow
        python -m venv .venv
    }
    & .\.venv\Scripts\python.exe -m pip install --upgrade pip
    & .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    if (-not $NoPlaywright) {
        & .\.venv\Scripts\python.exe -m playwright install chromium
    }
    if (-not (Test-Path ".env")) {
        Copy-Item ".env.example" ".env"
        Write-Host "Wrote backend/.env from .env.example — review APP_SECRET, DATABASE_URL." -ForegroundColor Yellow
    }
}
finally { Pop-Location }

# 2) Frontend
if (-not $NoFrontend) {
    Push-Location (Join-Path $root "frontend")
    try {
        npm install --no-audit --no-fund
    }
    finally { Pop-Location }
}

Write-Host "Install complete." -ForegroundColor Green
Write-Host "Next: scripts/run-dev.ps1" -ForegroundColor Green
