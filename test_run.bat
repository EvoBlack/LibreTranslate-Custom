@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo Testing LibreTranslate with Readiness Middleware
echo ================================================
venv\Scripts\python.exe main.py --host 127.0.0.1 --port 5000 --load-only en,hi --debug
pause

