$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
Push-Location (Join-Path $root "backend")
try {
    & .\.venv\Scripts\python.exe -m app.seed
}
finally { Pop-Location }
