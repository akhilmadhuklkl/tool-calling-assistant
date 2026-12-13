$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$examplePath = Join-Path $projectRoot ".env.example"
$localPath = Join-Path $projectRoot ".env"

if (-not (Test-Path -LiteralPath $examplePath)) {
    throw ".env.example is missing."
}

$requiredKeys = @(
    "OPENAI_API_KEY",
    "META_APP_SECRET",
    "WHATSAPP_VERIFY_TOKEN",
    "WHATSAPP_ACCESS_TOKEN",
    "WHATSAPP_PHONE_NUMBER_ID",
    "INSTAGRAM_VERIFY_TOKEN",
    "INSTAGRAM_ACCESS_TOKEN",
    "INSTAGRAM_ACCOUNT_ID",
    "LINKEDIN_CLIENT_ID",
    "LINKEDIN_CLIENT_SECRET",
    "LINKEDIN_REDIRECT_URI"
)

$exampleText = Get-Content -LiteralPath $examplePath -Raw
foreach ($key in $requiredKeys) {
    if ($exampleText -notmatch "(?m)^$key=") {
        throw ".env.example is missing the $key key."
    }
}

if (Test-Path -LiteralPath $localPath) {
    $localText = Get-Content -LiteralPath $localPath -Raw
    $placeholders = [regex]::Matches($localText, "replace_with_[A-Za-z0-9_]+")
    if ($placeholders.Count -gt 0) {
        throw ".env contains unchanged placeholder values. Replace them locally before use."
    }
}

Write-Host "Environment template validation passed."
exit 0
