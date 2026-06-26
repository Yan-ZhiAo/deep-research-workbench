$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
Set-Location (Join-Path $PSScriptRoot "backend")
& ".\.venv\Scripts\python.exe" "src\main.py"
