@echo off
REM Production server runner
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set HOST=0.0.0.0
set PORT=5000
set DEBUG=false

echo ============================================================
echo Simple Translation API - PRODUCTION MODE
echo ============================================================
echo.
echo Server will be accessible from external apps on port 5000
echo Using waitress production server (no rate limiting)
echo.
pause
echo Starting...
echo.

venv\Scripts\python.exe simple_translate_app.py

