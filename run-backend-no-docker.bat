@echo off
echo ============================================
echo CodePath Backend Setup (No Docker Required)
echo ============================================
echo.

cd backend

echo [1/3] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created!
) else (
    echo Virtual environment already exists.
)
echo.

echo [2/3] Activating virtual environment...
call venv\Scripts\activate
echo Virtual environment activated!
echo.

echo [3/3] Installing dependencies...
pip install -r requirements.txt
echo Dependencies installed!
echo.

echo ============================================
echo Starting FastAPI Backend Server...
echo ============================================
echo.
echo Backend will run on: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause