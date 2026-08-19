# Change directory to the folder containing this script
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptPath

Write-Host "===================================================" -ForegroundColor Red
Write-Host "🛑 Stopping InfluxDB 3 Core..." -ForegroundColor Red
Write-Host "===================================================" -ForegroundColor Red

docker compose down

Write-Host ""
Write-Host "✅ InfluxDB 3 Core stopped successfully." -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Green
Read-Host "Press Enter to exit"
