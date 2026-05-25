@echo off
REM ============================================
REM  AI Document Processor - One-Click Launcher
REM  Creates venv, installs deps, runs the app
REM ============================================

echo ============================================
echo  AI Document Processor - Setup ^& Launch
echo ============================================
echo.

cd /d "%~dp0"

REM Check Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo       Done.
) else (
    echo [1/3] Virtual environment already exists.
)

REM Activate virtual environment
echo [2/3] Installing dependencies...
call venv\Scripts\activate.bat

pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo       Done.

REM Run the app
echo [3/3] Launching Streamlit app...
echo.
echo ============================================
echo  App will open at: http://localhost:8501
echo  Press Ctrl+C to stop the server
echo ============================================
echo.

streamlit run app.py

pause
