@echo off
:: Change directory to the folder containing this batch file
cd /d "%~dp0"

echo ===================================================
echo 🚀 Starting InfluxDB 3 Core...
echo ===================================================
docker compose up -d

echo.
echo ⏳ Waiting for database server to initialize...
timeout /t 5 /nobreak >nul

echo.
echo 📁 Creating database 'PLC_Data_Bucket'...
docker exec influxdb3-core influxdb3 create database PLC_Data_Bucket --token apiv3_QATnJdZjP6alp7_8iPs6BZRi2zClpfLuB5QByxydg_sBsqsqh8OvjVppKWAcoBpYWFhBRprsX1GlceOspT9Xiw >nul 2>&1

echo.
echo ✅ InfluxDB 3 Core is running on http://localhost:8181
echo ✅ Database 'PLC_Data_Bucket' is ready.
echo ===================================================
pause
