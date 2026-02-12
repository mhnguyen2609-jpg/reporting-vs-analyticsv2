@echo off
echo ==========================================
echo      REPORT APP LAUNCHER
echo ==========================================

echo [1/2] Starting Backend Server (Port 8001)...
start "Report Backend API" cmd /k "cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"

echo [2/2] Starting Frontend Server...
start "Report Frontend UI" cmd /k "cd frontend && npm run dev"

echo.
echo ==========================================
echo App is starting!
echo Please wait a moment for servers to initialize.
echo.
echo Frontend will be available at: http://localhost:5173
echo Backend API will be available at: http://localhost:8001
echo.
echo Keep the two new terminal windows open.
echo ==========================================
pause
