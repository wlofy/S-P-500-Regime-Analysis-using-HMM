$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $projectRoot "backend"
$frontendPath = Join-Path $projectRoot "frontend"

$backendCommand = "Set-Location '$backendPath'; .\\venv\\Scripts\\Activate.ps1; uvicorn app.main:app --reload --port 8000"
$frontendCommand = "Set-Location '$frontendPath'; npm start"

Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $backendCommand
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $frontendCommand

Write-Host "Started backend and frontend in separate PowerShell windows."
