@echo off
REM Quick start script for Alibaba Image Search MVP on Windows

echo.
echo ========================================
echo  Alibaba Image Search MVP - Quick Start
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Checking Python version...
python --version

echo.
echo [2/4] Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [3/4] Installing Playwright browsers...
playwright install chromium

if errorlevel 1 (
    echo WARNING: Playwright installation had issues, but continuing...
)

echo.
echo [4/4] Starting FastAPI server...
echo.
echo Server will start on: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
