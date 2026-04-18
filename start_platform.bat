@echo off
title Book Intelligence Platform Launcher
color 0E

echo ===================================================
echo     Starting Book Intelligence Platform...
echo ===================================================
echo.

echo [1/2] Starting Django Backend (Port 8000)...
start "Backend Server" cmd /k "cd backend && call venv\Scripts\activate && python manage.py runserver"

timeout /t 3 /nobreak > nul

echo [2/2] Starting React Frontend (Port 5173)...
start "Frontend Server" cmd /k "cd frontend && npm run dev"

echo.
echo ===================================================
echo Both services are starting up in separate windows!
echo Make sure LM Studio is running on Port 1234.
echo.
echo You can access the UI at: http://localhost:5173
echo ===================================================
echo.
pause
