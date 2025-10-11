@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PYTHONUNBUFFERED=1

echo ================================================================
echo TESTING LIBRETRANSLATE - Watch for debug messages
echo ================================================================
echo.
echo Looking for these messages:
echo 1. "ABOUT TO MARK READY IN create_app()"
echo 2. "READINESS: Application marked as READY"
echo 3. "READINESS MIDDLEWARE INSTALLED"
echo.
echo Then browse to: http://127.0.0.1:5003
echo.
pause
echo.

venv\Scripts\python.exe main.py --host 127.0.0.1 --port 5003 --load-only en,hi --debug

pause

