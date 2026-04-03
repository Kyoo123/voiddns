@echo off
REM VoidDNS Startup Script for Windows

echo Starting VoidDNS Scanner...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start the application
echo Starting server on http://localhost:8000
echo Press Ctrl+C to stop the server
echo.
python main.py

pause
