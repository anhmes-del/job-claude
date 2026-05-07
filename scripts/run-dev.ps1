# Run backend + frontend in dev mode. Requires Postgres running locally.
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")

# 1) DB migrations
Push-Location (Join-Path $root "backend")
try {
    & .\.venv\Scripts\python.exe -m alembic upgrade head
    & .\.venv\Scripts\python.exe -m app.seed
}
finally { Pop-Location }

# 2) Start backend (background)
$backend = Start-Process -FilePath "$root\backend\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000" `
    -WorkingDirectory (Join-Path $root "backend") -PassThru

Write-Host "Backend started (pid $($backend.Id)) on http://localhost:8000" -ForegroundColor Green

# 3) Frontend (foreground)
Push-Location (Join-Path $root "frontend")
try {
    npm run dev
}
finally {
    Pop-Location
    Stop-Process -Id $backend.Id -ErrorAction SilentlyContinue
}
