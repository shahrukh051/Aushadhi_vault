@echo off
echo ===================================================
echo    Starting Aushadhi Vault Services
echo ===================================================

echo [1/2] Starting FastAPI Backend on Port 8000...
start "Aushadhi Vault - Backend" cmd /k "uvicorn backend.main:app --reload --port 8000"

echo [2/2] Starting Frontend UI on Port 8080...
start "Aushadhi Vault - Frontend" cmd /k "cd frontend && python -m http.server 8080"

echo.
echo Both services are now running in separate windows!
echo.
echo Access the system here: http://localhost:8080
echo Backend API Docs: http://localhost:8000/docs
echo.
pause
