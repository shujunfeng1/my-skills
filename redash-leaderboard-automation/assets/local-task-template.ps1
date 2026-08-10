param(
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $ProjectDir 'logs'
New-Item -ItemType Directory -Path $LogDir -Force | Out-Null

# Prefer user-level environment variables or load a permission-restricted local .env.
$required = @('REDASH_API_KEY', 'WECHAT_WEBHOOK_URL')
foreach ($name in $required) {
    if (-not (Get-Item "Env:$name" -ErrorAction SilentlyContinue).Value) {
        throw "Missing environment variable: $name"
    }
}

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$log = Join-Path $LogDir "leaderboard-$stamp.log"
$args = @('--output-dir', (Join-Path $env:TEMP 'leaderboard-output'))
if ($DryRun) { $args += '--dry-run' }

Push-Location $ProjectDir
try {
    python .\leaderboard.py @args *>&1 | Tee-Object -FilePath $log
    if ($LASTEXITCODE -ne 0) { throw "leaderboard.py exited with $LASTEXITCODE" }
} finally {
    Pop-Location
}
