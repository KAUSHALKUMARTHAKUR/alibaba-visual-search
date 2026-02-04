#!/bin/bash
# Quick start script for Alibaba Image Search MVP on Linux/macOS

echo ""
echo "========================================"
echo " Alibaba Image Search MVP - Quick Start"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.10+ from https://www.python.org/downloads/"
    exit 1
fi

echo "[1/4] Checking Python version..."
python3 --version

echo ""
echo "[2/4] Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "[3/4] Installing Playwright browsers..."
playwright install chromium

if [ $? -ne 0 ]; then
    echo "WARNING: Playwright installation had issues, but continuing..."
fi

echo ""
echo "[4/4] Starting FastAPI server..."
echo ""
echo "Server will start on: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
