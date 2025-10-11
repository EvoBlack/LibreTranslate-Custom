@echo off
REM Simple Translation API Runner
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8

echo ============================================================
echo Simple Translation API - English Hindi
echo ============================================================
echo.
echo Server will start on: http://127.0.0.1:5000
echo Press Ctrl+C to stop
echo.

venv\Scripts\python.exe simple_translate_app.py
