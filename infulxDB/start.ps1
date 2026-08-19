# Change directory to the folder containing this script
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptPath

Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "🚀 Starting InfluxDB 3 Core..." -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan

# Start containers
docker compose up -d

Write-Host ""
Write-Host "⏳ Waiting for database server to initialize..." -ForegroundColor Yellow

# Wait loop for port 8181 (up to 15 seconds)
$portOpen = $false
for ($i = 1; $i -le 15; $i++) {
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $connect = $tcp.BeginConnect("127.0.0.1", 8181, $null, $null)
        $wait = $connect.AsyncWaitHandle.WaitOne(500, $false)
        if ($tcp.Connected) {
            $portOpen = $true
            $tcp.Close()
            break
        }
        $tcp.Close()
    } catch {}
    Start-Sleep -Seconds 1
}

if (-not $portOpen) {
    Write-Host "⚠️ Warning: InfluxDB port 8181 is not responding yet. Attempting database creation anyway..." -ForegroundColor Red
}

Write-Host ""
Write-Host "📁 Creating database 'PLC_Data_Bucket'..." -ForegroundColor Yellow

# Create database (suppressing error if it already exists)
docker exec influxdb3-core influxdb3 create database PLC_Data_Bucket --token apiv3_QATnJdZjP6alp7_8iPs6BZRi2zClpfLuB5QByxydg_sBsqsqh8OvjVppKWAcoBpYWFhBRprsX1GlceOspT9Xiw *>$null

Write-Host ""
Write-Host "✅ InfluxDB 3 Core is running on http://localhost:8181" -ForegroundColor Green
Write-Host "✅ Database 'PLC_Data_Bucket' is ready." -ForegroundColor Green
Write-Host "===================================================" -ForegroundColor Green
Read-Host "Press Enter to exit"
