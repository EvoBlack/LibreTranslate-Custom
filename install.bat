@echo off
REM Installation script for Simple Translation API
cd /d "%~dp0"

echo ============================================================
echo Installing Simple Translation API
echo ============================================================
echo.

echo [1/3] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/3] Installing Python dependencies...
venv\Scripts\pip.exe install -r requirements-simple.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [3/3] Installing Argos translation models (en, hi)...
venv\Scripts\python.exe scripts/install_models.py --load_only_lang_codes en,hi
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
echo To start the server, run: run.bat
echo Or: venv\Scripts\python.exe simple_translate_app.py
echo.
pause

