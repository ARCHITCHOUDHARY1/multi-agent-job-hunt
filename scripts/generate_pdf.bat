@echo off
REM Convert Markdown to PDF using pandoc or grip

echo ========================================
echo  Multi-Agent Job Hunt System
echo  Documentation PDF Generator
echo ========================================
echo.

REM Check if pandoc is installed
where pandoc >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [1/2] Pandoc found! Converting to PDF...
    pandoc COMPLETE_SYSTEM_DOCUMENTATION.md -o COMPLETE_SYSTEM_DOCUMENTATION.pdf ^
        --pdf-engine=wkhtmltopdf ^
        --metadata title="Multi-Agent Job Hunt System - Complete Documentation" ^
        --metadata author="Antigravity AI Assistant" ^
        --toc ^
        --toc-depth=3 ^
        --number-sections
    
    if %ERRORLEVEL% EQU 0 (
        echo [2/2] ✅ PDF created successfully!
        echo       Location: COMPLETE_SYSTEM_DOCUMENTATION.pdf
    ) else (
        echo [ERROR] PDF conversion failed. Trying alternative method...
        goto :alternative
    )
) else (
    echo [WARNING] Pandoc not found.
    goto :alternative
)

goto :end

:alternative
echo.
echo Alternative conversion methods:
echo.
echo Option 1: Install Pandoc
echo   - Download: https://pandoc.org/installing.html
echo   - Then run: pandoc COMPLETE_SYSTEM_DOCUMENTATION.md -o COMPLETE_SYSTEM_DOCUMENTATION.pdf
echo.
echo Option 2: Use Online Converter
echo   - Visit: https://md2pdf.netlify.app/
echo   - Or: https://www.markdowntopdf.com/
echo   - Upload: COMPLETE_SYSTEM_DOCUMENTATION.md
echo.
echo Option 3: Use VS Code Extension
echo   - Install: "Markdown PDF" extension
echo   - Right-click the .md file
echo   - Select: "Markdown PDF: Export (pdf)"
echo.
echo Option 4: Use Python (included in your project)
echo   - Run: python scripts/md_to_pdf.py
echo.

:end
echo.
echo Documentation is ready at: COMPLETE_SYSTEM_DOCUMENTATION.md
pause
