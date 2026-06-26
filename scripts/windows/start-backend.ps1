$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location (Join-Path $root "backend")
& ".\.venv\Scripts\python.exe" "src\main.py"
