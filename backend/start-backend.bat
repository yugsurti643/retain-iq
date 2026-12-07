@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH.
  echo Please install Python 3.10+ and try again.
  pause
  exit /b 1
)

echo Installing backend dependencies...
python -m pip install -r requirements.txt

echo Starting RetainIQ backend API...
python -m uvicorn main:app --host 0.0.0.0 --port 8000
