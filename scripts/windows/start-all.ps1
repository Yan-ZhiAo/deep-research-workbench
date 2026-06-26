$ErrorActionPreference = "Stop"
$scriptDir = $PSScriptRoot
$root = (Resolve-Path (Join-Path $scriptDir "..\..")).Path
$logs = Join-Path $root "logs"
$runDir = Join-Path $root ".run"
New-Item -ItemType Directory -Path $logs -Force | Out-Null
New-Item -ItemType Directory -Path $runDir -Force | Out-Null

$backend = Start-Process powershell.exe `
  -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $scriptDir 'start-backend.ps1')`"" `
  -WorkingDirectory $root `
  -PassThru

$frontend = Start-Process powershell.exe `
  -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$(Join-Path $scriptDir 'start-frontend.ps1')`"" `
  -WorkingDirectory $root `
  -PassThru

Set-Content -Path (Join-Path $runDir "backend.pid") -Value $backend.Id
Set-Content -Path (Join-Path $runDir "frontend.pid") -Value $frontend.Id

Write-Host "Backend:  http://localhost:8000"
Write-Host "Frontend: http://localhost:5174"
