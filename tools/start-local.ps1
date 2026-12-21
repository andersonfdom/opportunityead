$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$stateFile = Join-Path $projectRoot 'artifacts\private\local-processes.json'
$logRoot = Join-Path $projectRoot 'artifacts\private\logs'
if (-not (Test-Path -LiteralPath (Join-Path $projectRoot 'backend\opportunityead.env')) -and -not (Test-Path -LiteralPath (Join-Path $projectRoot '.env'))) { throw 'Configure backend/opportunityead.env from .env.example first.' }
foreach ($port in @(8000,5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { throw "Port $port is already in use; no existing process was stopped." }
}
New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
$runId = Get-Date -Format 'yyyyMMdd-HHmmss'
$backendProcess = Start-Process -FilePath (Join-Path $projectRoot '.runtime\python31317\python.exe') -ArgumentList @('-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000','--no-access-log','--no-proxy-headers') -WorkingDirectory (Join-Path $projectRoot 'backend') -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $logRoot "$runId-api.out.log") -RedirectStandardError (Join-Path $logRoot "$runId-api.err.log")
$frontendProcess = Start-Process -FilePath (Get-Command node).Source -ArgumentList @('server.mjs') -WorkingDirectory (Join-Path $projectRoot 'frontend') -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $logRoot "$runId-web.out.log") -RedirectStandardError (Join-Path $logRoot "$runId-web.err.log")
@($backendProcess,$frontendProcess) | ForEach-Object { @{id=$_.Id; started=$_.StartTime.ToUniversalTime().ToString('o'); executable=$_.Path} } | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
Write-Output 'Local site: http://localhost:5173 | API: http://127.0.0.1:8000/api/docs'
Write-Output 'O frontend usa /api e encaminha para a API local em http://127.0.0.1:8000 por padrão.'
