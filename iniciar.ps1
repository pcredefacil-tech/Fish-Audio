# Abre a interface web de clonagem de voz
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
Write-Host "Abrindo a interface web em http://127.0.0.1:7860 ..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" app.py
