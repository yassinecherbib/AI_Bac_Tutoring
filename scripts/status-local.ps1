$ErrorActionPreference = 'Continue'
$projectRoot = Split-Path -Parent $PSScriptRoot
$statePath = Join-Path $projectRoot '.local-runtime\state.json'

function Probe([string]$url) {
    try { return Invoke-RestMethod -Uri $url -UseBasicParsing -TimeoutSec 3 } catch { return $null }
}

$live = Probe 'http://127.0.0.1:8000/api/v1/health/live'
$ready = Probe 'http://127.0.0.1:8000/api/v1/health/ready'
$frontend = $false
try { $frontend = (Invoke-WebRequest 'http://127.0.0.1:5175/auth/login' -UseBasicParsing -TimeoutSec 3).StatusCode -eq 200 } catch {}

Write-Host "API process:      $(if ($live) { 'running' } else { 'stopped' })"
Write-Host "Database:         $(if ($ready) { $ready.dependencies.database.status } else { 'unavailable or degraded' })"
Write-Host "SPA deep link:    $(if ($frontend) { 'running' } else { 'stopped' })"
if (Test-Path -LiteralPath $statePath) {
    $state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
    Write-Host "Recorded PIDs:    backend=$($state.backend_pid), frontend=$($state.frontend_pid)"
} else {
    Write-Host 'Recorded PIDs:    none'
}
