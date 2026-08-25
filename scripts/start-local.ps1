[CmdletBinding()]
param(
    [switch]$Rebuild,
    [switch]$SkipInstall
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendRoot = Join-Path $projectRoot 'backend'
$frontendRoot = Join-Path $projectRoot 'frontend'
$runtimeRoot = Join-Path $projectRoot '.local-runtime'
$statePath = Join-Path $runtimeRoot 'state.json'
New-Item -ItemType Directory -Force -Path $runtimeRoot | Out-Null
$priorState = if (Test-Path -LiteralPath $statePath) {
    try { Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json } catch { $null }
} else { $null }

function Resolve-Executable([string]$name, [string]$overrideVariable) {
    $override = [Environment]::GetEnvironmentVariable($overrideVariable)
    if ($override -and (Test-Path -LiteralPath $override)) { return $override }
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    return $null
}

function Test-BackendRuntime([string]$pythonPath) {
    if (-not $pythonPath -or -not (Test-Path -LiteralPath $pythonPath)) { return $false }
    try { & $pythonPath -c "import fastapi, httpx, uvicorn" 2>$null; return $LASTEXITCODE -eq 0 } catch { return $false }
}

function Get-Json([string]$url) {
    try { return (Invoke-RestMethod -Uri $url -UseBasicParsing -TimeoutSec 3) } catch { return $null }
}

function Test-BackendLive {
    $health = Get-Json 'http://127.0.0.1:8000/api/v1/health/live'
    return $health -and $health.status -eq 'ok' -and $health.service -eq 'TuniBAC AI API' -and $health.version
}

function Test-FrontendRoute {
    try {
        $response = Invoke-WebRequest -Uri 'http://127.0.0.1:5175/auth/login' -UseBasicParsing -TimeoutSec 3
        return $response.StatusCode -eq 200 -and $response.Content -match '<div id="root"></div>'
    } catch { return $false }
}

function Test-PortListening([int]$port) {
    return @(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue).Count -gt 0
}

if ((Test-BackendLive) -and (Test-FrontendRoute)) {
    Write-Host 'TuniBAC local stack is already running.' -ForegroundColor Green
    Write-Host '  App: http://127.0.0.1:5175/'
    Write-Host '  API: http://127.0.0.1:8000/api/v1/health/ready'
    exit 0
}

$venvRoot = Join-Path $backendRoot '.venv'
$venvPython = Join-Path $venvRoot 'Scripts\python.exe'
if (-not (Test-BackendRuntime $venvPython)) {
    $pythonPath = Resolve-Executable 'python' 'TUNIBAC_PYTHON'
    if (-not $pythonPath) { $pythonPath = Resolve-Executable 'py' 'TUNIBAC_PYTHON' }
    if (-not $pythonPath) { throw "Le runtime Python du projet est inutilisable et aucun Python système n’est disponible. Installe Python 3.11+ ou définis TUNIBAC_PYTHON." }

    if (Test-Path -LiteralPath $venvRoot) {
        $recoveryPath = "$venvRoot.recovery-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
        Move-Item -LiteralPath $venvRoot -Destination $recoveryPath
        Write-Host "Environnement Python corrompu déplacé vers $recoveryPath"
    }
    Write-Host "Création de l’environnement Python local…"
    & $pythonPath -m venv $venvRoot
    if ($LASTEXITCODE -ne 0) { throw "Impossible de créer l’environnement Python local." }
    if ($SkipInstall) { throw "Les dépendances Python doivent être installées. Relance sans -SkipInstall." }
    & $venvPython -m pip install -r (Join-Path $backendRoot 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw "Impossible d’installer les dépendances Python." }
}

$nodePath = Resolve-Executable 'node' 'TUNIBAC_NODE'
if (-not $nodePath) { throw "Node.js est requis pour servir l’interface. Installe Node 20 LTS+ ou définis TUNIBAC_NODE." }

$distIndex = Join-Path $frontendRoot 'dist\index.html'
if ($Rebuild -or -not (Test-Path -LiteralPath $distIndex)) {
    $npmPath = Resolve-Executable 'npm' 'TUNIBAC_NPM'
    if (-not $npmPath) { throw "npm est requis uniquement pour construire l’interface. Installe Node/npm ou rétablis frontend/dist." }
    if (-not (Test-Path -LiteralPath (Join-Path $frontendRoot 'node_modules'))) {
        if ($SkipInstall) { throw "Les dépendances frontend sont absentes. Relance sans -SkipInstall." }
        Write-Host "Installation déterministe des dépendances frontend…"
        & $npmPath --prefix $frontendRoot ci
        if ($LASTEXITCODE -ne 0) { throw "npm ci a échoué." }
    }
    Write-Host "Construction de l’interface…"
    & $npmPath --prefix $frontendRoot run build
    if ($LASTEXITCODE -ne 0) { throw "La construction frontend a échoué." }
}

if ((Test-PortListening 8000) -and -not (Test-BackendLive)) { throw "Le port 8000 est occupé par un processus qui n’est pas l’API TuniBAC attendue." }
if ((Test-PortListening 5175) -and -not (Test-FrontendRoute)) { throw "Le port 5175 est occupé par un processus qui n’est pas le serveur SPA TuniBAC attendu." }

$backendLog = Join-Path $runtimeRoot 'backend.log'
$backendErrorLog = Join-Path $runtimeRoot 'backend.error.log'
$frontendLog = Join-Path $runtimeRoot 'frontend.log'
$frontendErrorLog = Join-Path $runtimeRoot 'frontend.error.log'
$backendProcess = $null
$frontendProcess = $null

try {
    if (-not (Test-BackendLive)) {
        $backendProcess = Start-Process -FilePath $venvPython -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000') -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $backendLog -RedirectStandardError $backendErrorLog
    }
    if (-not (Test-FrontendRoute)) {
        $frontendProcess = Start-Process -FilePath $nodePath -ArgumentList @('serve-dist.mjs') -WorkingDirectory $frontendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $frontendLog -RedirectStandardError $frontendErrorLog
    }

    $deadline = (Get-Date).AddSeconds(25)
    do {
        $backendReady = Test-BackendLive
        $frontendReady = Test-FrontendRoute
        if ($backendReady -and $frontendReady) { break }
        Start-Sleep -Milliseconds 500
    } while ((Get-Date) -lt $deadline)
    if (-not $backendReady) { throw "L’API ne répond pas correctement. Consulte $backendErrorLog" }
    if (-not $frontendReady) { throw "L’interface ne répond pas correctement. Consulte $frontendErrorLog" }

    [pscustomobject]@{
        backend_pid = if ($backendProcess) { $backendProcess.Id } else { $priorState.backend_pid }
        frontend_pid = if ($frontendProcess) { $frontendProcess.Id } else { $priorState.frontend_pid }
        started_at = (Get-Date).ToUniversalTime().ToString('o')
    } | ConvertTo-Json | Set-Content -LiteralPath $statePath -Encoding utf8

    $ready = Get-Json 'http://127.0.0.1:8000/api/v1/health/ready'
    Write-Host 'TuniBAC local stack is running.' -ForegroundColor Green
    Write-Host '  App:   http://127.0.0.1:5175/'
    Write-Host '  Login: http://127.0.0.1:5175/auth/login'
    Write-Host "  Data:  $(if ($ready -and $ready.status -eq 'ok') { 'ready' } else { 'degraded — run .\scripts\doctor-local.ps1' })"
    Write-Host '  Stop:  .\scripts\stop-local.ps1'
} catch {
    foreach ($process in @($backendProcess, $frontendProcess)) {
        if ($process -and -not $process.HasExited) { Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue }
    }
    throw
}
