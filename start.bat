@echo off
echo Starting Semantic-SQL-Agent V2...
echo.

echo [0/3] Installing backend dependencies...
pip install -r requirements.txt > nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: Some dependencies may have failed to install.
)

echo [1/3] Starting backend on port 8001...
start "Backend" cmd /k "python -m uvicorn api.server:app --reload --port 8001"

timeout /t 2 /nobreak > nul

echo [2/3] Starting frontend on port 5173...
cd frontend
start "Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo   Backend:  http://localhost:8001
echo   Frontend: http://localhost:5173
echo ========================================
echo.
echo Press any key to exit (servers will keep running)...
pause > nul
