#!/usr/bin/env bash
# ============================================
#  AI Document Processor - One-Click Launcher
#  Creates venv, installs deps, runs the app
# ============================================

set -e

echo "============================================"
echo " AI Document Processor - Setup & Launch"
echo "============================================"
echo ""

cd "$(dirname "$0")"

# Check Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "[ERROR] Python is not installed or not in PATH."
        echo "Please install Python 3.10+ from https://python.org"
        exit 1
    fi
    PYTHON=python
else
    PYTHON=python3
fi

echo "Using: $($PYTHON --version)"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[1/3] Creating virtual environment..."
    $PYTHON -m venv venv
    echo "      Done."
else
    echo "[1/3] Virtual environment already exists."
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "[2/3] Installing dependencies..."
pip install -r requirements.txt --quiet
echo "      Done."

# Run the app
echo "[3/3] Launching Streamlit app..."
echo ""
echo "============================================"
echo " App will open at: http://localhost:8501"
echo " Press Ctrl+C to stop the server"
echo "============================================"
echo ""

streamlit run app.py
