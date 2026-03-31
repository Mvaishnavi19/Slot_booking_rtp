@echo off
title RTP Project - Real-Time Department Management
color 0A
echo.
echo ========================================================
echo    RTP PROJECT - REAL-TIME PROGRAMMING
echo    MGIT IT Department Management System
echo ========================================================
echo.

echo [1/4] Activating virtual environment...
call venv\Scripts\activate
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo [2/4] Installing dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [3/4] Initializing database...
python init_db.py
if errorlevel 1 (
    echo ERROR: Failed to initialize database
    pause
    exit /b 1
)

echo [4/4] Starting RTP Project server...
echo.
echo ========================================================
echo  SERVER STARTING - Open your browser to:
echo  http://localhost:5000
echo.
echo  Login Credentials:
echo  Admin: admin@mgit.ac.in / admin123
echo  Faculty: rajesh@mgit.ac.in / faculty123
echo ========================================================
echo.
python run.py
