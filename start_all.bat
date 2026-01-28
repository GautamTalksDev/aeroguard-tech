@echo off
REM AeroGuard Tech - Windows Startup Script
REM Starts both API and Dashboard servers

echo ============================================================
echo AeroGuard Tech - Starting All Services
echo ============================================================
echo.

REM Check if API is already running
netstat -an | findstr ":8000" >nul
if %errorlevel% == 0 (
    echo [INFO] API server already running on port 8000
) else (
    echo [INFO] Starting API server...
    start "AeroGuard API" cmd /k "cd packages\api && python -m uvicorn main:app --host 0.0.0.0 --port 8000"
    timeout /t 3 /nobreak >nul
)

REM Check if Dashboard is already running
netstat -an | findstr ":5173" >nul
if %errorlevel% == 0 (
    echo [INFO] Dashboard already running on port 5173
) else (
    echo [INFO] Starting Dashboard...
    start "AeroGuard Dashboard" cmd /k "cd packages\dashboard && npm run dev"
    timeout /t 5 /nobreak >nul
)

echo.
echo ============================================================
echo Services Status
echo ============================================================
echo [INFO] API Server: http://127.0.0.1:8000
echo [INFO] Dashboard: http://localhost:5173
echo [INFO] API Docs: http://127.0.0.1:8000/docs
echo.
echo ============================================================
echo Next Steps
echo ============================================================
echo 1. Open http://localhost:5173 in your browser
echo 2. All buttons should work with live API
echo 3. Check API docs at http://127.0.0.1:8000/docs
echo.
echo Press any key to run API verification...
pause >nul

cd packages\api
python verify_stability.py

echo.
echo Press any key to exit...
pause >nul
