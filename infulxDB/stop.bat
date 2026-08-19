@echo off
cd /d "%~dp0"
echo ===================================================
echo 🛑 Stopping InfluxDB 3 Core...
echo ===================================================
docker compose down
echo.
echo ✅ InfluxDB 3 Core stopped successfully.
echo ===================================================
pause
