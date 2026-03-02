@echo off
echo Starting Expense Tracker...
echo.
echo [1/4] Installing backend dependencies...
cd /d "%~dp0backend"
python -m pip install -r requirements.txt --quiet
echo Done.
echo.
echo [2/4] Installing frontend dependencies...
cd /d "%~dp0frontend"
call npm install --silent
echo Done.
echo.
echo [3/4] Starting backend server...
cd /d "%~dp0backend"
start "Expense Tracker - Backend" cmd /k "python run.py"
echo Backend starting on http://127.0.0.1:5000
echo.
echo [4/4] Starting frontend server...
cd /d "%~dp0frontend"
start "Expense Tracker - Frontend" cmd /k "npm run dev"
echo Frontend starting on http://localhost:5173
echo.
timeout /t 5 /nobreak >nul
start http://localhost:5173
echo.
echo Both servers running. Browser should open automatically.
echo Close the two server windows to stop.
pause
