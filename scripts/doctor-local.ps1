$ErrorActionPreference = 'Continue'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $projectRoot 'backend'
$venvPython = Join-Path $backendRoot '.venv\Scripts\python.exe'

function Check([string]$label, [scriptblock]$test) {
    try { if (& $test) { Write-Host "OK   $label" -ForegroundColor Green; return } } catch {}
    Write-Host "FAIL $label" -ForegroundColor Red
}

Check 'Python environment' { Test-Path -LiteralPath $venvPython }
Check 'Frontend build' { Test-Path -LiteralPath (Join-Path $projectRoot 'frontend\dist\index.html') }
Check 'Live API' { (Invoke-RestMethod 'http://127.0.0.1:8000/api/v1/health/live' -TimeoutSec 3).service -eq 'TuniBAC AI API' }
Check 'Database readiness' { (Invoke-RestMethod 'http://127.0.0.1:8000/api/v1/health/ready' -TimeoutSec 4).status -eq 'ok' }
Check 'SPA deep link' { (Invoke-WebRequest 'http://127.0.0.1:5175/auth/login' -UseBasicParsing -TimeoutSec 3).StatusCode -eq 200 }
if (Test-Path -LiteralPath (Join-Path $backendRoot '.env')) { Write-Host 'INFO Backend configuration is present (values are intentionally not displayed).' -ForegroundColor Cyan }
