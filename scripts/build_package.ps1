$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$distDirectory = Join-Path $projectRoot "dist"

Push-Location $projectRoot
try {
    Remove-Item -LiteralPath $distDirectory -Recurse -Force -ErrorAction SilentlyContinue
    python -m build --wheel --no-isolation --outdir $distDirectory
    if ($LASTEXITCODE -ne 0) {
        throw "Package build failed with exit code $LASTEXITCODE."
    }
    Write-Host "Package build completed: $distDirectory"
}
finally {
    Pop-Location
}
