$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $projectRoot
try {
    $trackedEnvFiles = git ls-files | Where-Object { $_ -match '(^|/|\\)\.env($|\.)' -and $_ -notmatch '\.env\.example$' }
    if ($trackedEnvFiles) {
        throw "A real environment file is tracked by Git. Remove it before committing."
    }

    $patterns = @(
        'sk-[A-Za-z0-9]{20,}',
        'ghp_[A-Za-z0-9]{20,}',
        'github_pat_[A-Za-z0-9_]{20,}',
        'AKIA[A-Z0-9]{16}',
        'ASIA[A-Z0-9]{16}',
        '-----BEGIN [A-Z ]*PRIVATE KEY-----'
    )
    foreach ($pattern in $patterns) {
        $matches = git grep -I -n -E $pattern -- ':!*.example' 2>$null
        if ($matches) {
            throw "A possible credential pattern was found. Review tracked files before committing."
        }

        $diffMatches = @(
            (git diff --cached --unified=0 -- . ':!scripts/run_security_scan.ps1' 2>$null | Select-String -Pattern $pattern),
            (git diff --unified=0 -- . ':!scripts/run_security_scan.ps1' 2>$null | Select-String -Pattern $pattern)
        )
        if ($diffMatches | Where-Object { $_ }) {
            throw "A possible credential pattern was found in a staged or working-tree change. Review it before committing."
        }
    }

    git diff --check
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }

    Write-Host "Security scan passed."
}
finally {
    Pop-Location
}
