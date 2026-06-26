$ErrorActionPreference = "SilentlyContinue"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$runDir = Join-Path $root ".run"
$processIds = @()
foreach ($name in @("backend", "frontend")) {
  $pidFile = Join-Path $runDir "$name.pid"
  if (Test-Path -LiteralPath $pidFile) {
    $processId = Get-Content -LiteralPath $pidFile | Select-Object -First 1
    if ($processId) {
      $processIds += [int]$processId
    }
    Remove-Item -LiteralPath $pidFile -Force
  }
}

foreach ($port in @(8000, 5174)) {
  $connections = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
  foreach ($connection in $connections) {
    if ($connection.OwningProcess) {
      $processIds += [int]$connection.OwningProcess
    }
  }
}

foreach ($processId in ($processIds | Sort-Object -Unique)) {
  Stop-Process -Id $processId -Force
}

Write-Host "Stopped project processes recorded in .run."
