@echo off
echo ============================================================
echo Quick Setup Script
echo ============================================================
echo.

echo [Step 1/3] Creating .env file...
if exist .env (
    echo .env already exists, skipping
) else (
    copy .env.example .env
    echo Created .env file
)
echo.

echo [Step 2/3] Installing dependencies...
echo This may take 2-3 minutes...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies
    echo Try: python -m pip install --upgrade pip
    echo Then run this script again
    pause
    exit /b 1
)
echo.

echo [Step 3/3] Testing installation...
python -c "import langchain; import chromadb; print('✅ Core packages installed')"
if errorlevel 1 (
    echo ERROR: Package import failed
    pause
    exit /b 1
)
echo.

echo ============================================================
echo ✅ Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Edit .env file and add your Groq API key
echo    Get key from: https://console.groq.com/keys
echo.
echo 2. Test the system:
echo    python test_all_phases.py path\to\resume.pdf
echo.
pause
