@echo off
REM MedAI Backend — Windows Quick Launcher
REM Installs dependencies and starts the FastAPI server on port 8000

echo ============================================
echo  MedAI Backend — Rare Disease Finder v1.0
echo ============================================

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

REM Install dependencies if needed
echo Installing / verifying dependencies...
pip install -r requirements.txt --quiet

echo.
echo Starting FastAPI server at http://localhost:8000
echo Open your browser to http://localhost:8000 to use MedAI.
echo Press Ctrl+C to stop the server.
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
