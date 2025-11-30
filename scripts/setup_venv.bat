@echo off
echo ============================================================
echo Setting up Virtual Environment for Job Hunt System
echo ============================================================
echo.

REM Create virtual environment
echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment created
echo.

REM Activate virtual environment
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Upgrade pip
echo [3/4] Upgrading pip...
python -m pip install --upgrade pip
echo ✓ pip upgraded
echo.

REM Install dependencies
echo [4/4] Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env:
echo    copy .env.example .env
echo.
echo 2. Edit .env and add your API keys:
echo    - GROQ_API_KEY or ANTHROPIC_API_KEY
echo.
echo 3. Activate virtual environment (when needed):
echo    venv\Scripts\activate
echo.
echo 4. Test with your resume:
echo    python test_phase1.py path\to\resume.pdf
echo.
pause
