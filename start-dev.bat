@echo off
setlocal
cd /d "%~dp0"

start "RetainIQ Backend" cmd /k "%~dp0backend\start-backend.bat"

timeout /t 6 /nobreak >nul

start "RetainIQ Frontend" cmd /k "%~dp0frontend\start-frontend.bat"

start "" http://localhost:5173

echo RetainIQ development stack started.
echo Frontend: http://localhost:5173
echo Backend: http://localhost:8000/docs
echo Close both terminal windows to stop the app.
