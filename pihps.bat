@echo off
if "%1"=="" goto usage
if "%1"=="start" goto start

:usage
echo Usage: pihps start
exit /b 1

:start
echo [PIHPS] Starting local environment...
cd backend

if not exist "venv" (
    echo [PIHPS] Creating virtual environment...
    python -m venv venv
)

echo [PIHPS] Activating virtual environment...
call venv\Scripts\activate.bat

echo [PIHPS] Installing/Checking dependencies...
pip install -r requirements.txt

echo [PIHPS] Starting FastAPI server on port 8000...
echo [PIHPS] You can access the app at http://localhost:8000
uvicorn main:app --reload --port 8000
