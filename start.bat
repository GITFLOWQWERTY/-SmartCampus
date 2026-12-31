@echo off
cd /d "%~dp0project"
setlocal
set "PY=..\..\..\..\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" python -m venv .venv
if not exist "%PY%" goto fail
"%PY%" -c "import flask,requests" 2>nul
if errorlevel 1 "%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
"%PY%" app.py --open
if not errorlevel 1 exit /b
:fail
pause
