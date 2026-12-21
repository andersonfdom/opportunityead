$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$runtimeRoot = Join-Path $projectRoot '.runtime\python31317'
$pythonExe = Join-Path $runtimeRoot 'python.exe'
if ((& node --version) -ne 'v24.20.0') { throw 'Node.js 24.20.0 is required.' }
if ((& npm --version) -ne '11.19.0') { throw 'npm 11.19.0 is required.' }
if (-not (Test-Path -LiteralPath $pythonExe)) {
    New-Item -ItemType Directory -Path $runtimeRoot -Force | Out-Null
    $archivePath = Join-Path $projectRoot '.runtime\python-3.13.17-embed-amd64.zip'
    Invoke-WebRequest 'https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip' -OutFile $archivePath
    $expectedHash = '9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38'
    if ((Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedHash) { throw 'Python archive integrity check failed.' }
    Expand-Archive -LiteralPath $archivePath -DestinationPath $runtimeRoot
    @('python313.zip', '.', 'Lib/site-packages', '../../backend', '../../tools', 'import site') | Set-Content -LiteralPath (Join-Path $runtimeRoot 'python313._pth') -Encoding utf8
}
if ((& $pythonExe --version) -ne 'Python 3.13.17') { throw 'Unexpected isolated Python version.' }
# The installed host Python supplies pip; application/tests run on the isolated interpreter.
& python -m pip install --target (Join-Path $runtimeRoot 'Lib\site-packages') --python-version 3.13 --implementation cp --abi cp313 --platform win_amd64 --only-binary=:all: -r (Join-Path $projectRoot 'backend\requirements-dev.lock.txt')
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
Push-Location (Join-Path $projectRoot 'frontend')
try { & npm ci; if ($LASTEXITCODE -ne 0) { throw 'npm ci failed.' }; & npm run build; if ($LASTEXITCODE -ne 0) { throw 'Build failed.' } }
finally { Pop-Location }
Write-Output 'Runtime prepared. Configure the ignored backend/opportunityead.env before starting the application.'
