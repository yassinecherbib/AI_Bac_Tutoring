$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$statePath = Join-Path $projectRoot '.local-runtime\state.json'
if (-not (Test-Path -LiteralPath $statePath)) { Write-Host "Aucun processus démarré par le lanceur n’est enregistré."; exit 0 }
$state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
foreach ($processId in @($state.backend_pid, $state.frontend_pid)) {
    if ($processId) {
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if ($process) { Stop-Process -Id $processId -Force; Write-Host "Processus $processId arrêté." }
    }
}
Remove-Item -LiteralPath $statePath -Force
