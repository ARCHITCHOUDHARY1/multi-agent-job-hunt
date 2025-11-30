@echo off
echo ================================================================
echo   Multi-Agent Job Hunt System - Enhanced Starter
echo ================================================================
echo.

REM Check if backend is already running
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% == 0 (
    echo Backend is already running on port 8000
) else (
    echo Starting backend on port 8000...
    start "Job Hunt Backend" cmd /k "python -m uvicorn src.api:app --host 0.0.0.0 --port 8000"
    timeout /t 5 /nobreak >nul
)

echo.
echo Starting enhanced frontend v2.1 on port 7860...
start "Job Hunt Frontend" cmd /k "python src/frontend_enhanced_v2.py"

echo.
echo ================================================================
echo   System Starting...
echo ================================================================
echo.
echo   Frontend: http://localhost:7860
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo   Press Ctrl+C in the opened windows to stop
echo ================================================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:7860

pause
