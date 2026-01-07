@echo off
REM Life Science Research Agent - Double-click to start (Windows)

cd /d "%~dp0"

echo ===============================================================
echo.
echo    Life Science Research Agent
echo    AI-Powered Scientific Research ^& Hypothesis Generation
echo.
echo ===============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    python3 --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python is not installed!
        echo Please install Python from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        echo.
        pause
        exit /b 1
    )
    set PYTHON=python3
) else (
    set PYTHON=python
)

echo Checking dependencies...

REM Install dependencies
%PYTHON% -m pip install -q flask flask-cors openai requests reportlab python-dotenv 2>nul

echo Dependencies ready
echo.
echo Starting server...
echo Opening browser at http://localhost:5000
echo.
echo To stop the server, close this window or press Ctrl+C
echo.
echo ===============================================================
echo.

REM Open browser after delay
start "" timeout /t 2 /nobreak >nul & start http://localhost:5000

REM Run the application
%PYTHON% run.py

pause
