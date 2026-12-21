$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$stateFile = Join-Path $projectRoot 'artifacts\private\local-processes.json'
if (-not (Test-Path -LiteralPath $stateFile)) { Write-Output 'No locally owned process record.'; exit }
foreach ($record in (Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json)) {
    $ownedProcess = Get-Process -Id $record.id -ErrorAction SilentlyContinue
    if ($ownedProcess -and $ownedProcess.StartTime.ToUniversalTime().Ticks -eq ([datetime]$record.started).ToUniversalTime().Ticks -and $ownedProcess.Path -eq $record.executable) {
        Stop-Process -Id $ownedProcess.Id
        Write-Output "Stopped owned process $($ownedProcess.Id)."
    }
}
