@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8

echo ============================================================
echo Testing LibreTranslate with Debug Output
echo ============================================================
echo.
echo Watch for these messages:
echo 1. "READINESS MIDDLEWARE INSTALLED"
echo 2. "MARKING APPLICATION AS READY"  
echo 3. "Application marked as READY"
echo.
echo Then test: http://127.0.0.1:5000/
echo.
pause
echo.

venv\Scripts\python.exe main.py --host 127.0.0.1 --port 5000 --load-only en,hi --debug

pause

