@echo off
REM Installation script for Simple Translation API
cd /d "%~dp0"

echo ============================================================
echo Installing Multilingual Translation API
echo ============================================================
echo.

echo [1/3] Creating virtual environment...
if not exist venv (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists
)

echo [2/3] Installing Python dependencies...
venv\Scripts\pip.exe install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [3/3] Installing Argos translation models...
echo.
echo You can install these language combinations:
echo   en,hi = English-Hindi only
echo   en,hi,mr = English-Hindi-Marathi
echo   en,es,fr,de,hi = Multiple European + Hindi
echo.
set /p LANGUAGES="Enter language codes (default: en,hi): "
if "%LANGUAGES%"=="" set LANGUAGES=en,hi

echo Installing models for: %LANGUAGES%
venv\Scripts\python.exe scripts/install_models.py --load_only_lang_codes %LANGUAGES%
if errorlevel 1 (
    echo ERROR: Failed to install models
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Installed languages: %LANGUAGES%
echo.
echo To start the server:
echo   - Development: run.bat
echo   - Production:  set DEBUG=false ^&^& run.bat
echo.
pause

