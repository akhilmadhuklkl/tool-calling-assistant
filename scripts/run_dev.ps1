param(
    [int]$Port = 8002
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Project virtual environment not found. Create .venv first."
}

Push-Location $projectRoot
try {
    Write-Host "AI Mission Control: http://127.0.0.1:$Port/ui/"
    Write-Host "API health:        http://127.0.0.1:$Port/health"
    & $python -m uvicorn app.main:app --reload --host 127.0.0.1 --port $Port
}
finally {
    Pop-Location
}
