"""
AI Document Processor - Setup & Launch Script
Creates virtual environment, installs dependencies, and runs the Streamlit app.

Usage:
    python start.py
"""

import subprocess
import sys
import os
from pathlib import Path


def main():
    project_dir = Path(__file__).parent
    venv_dir = project_dir / "venv"
    requirements = project_dir / "requirements.txt"

    # Determine platform-specific paths
    if sys.platform == "win32":
        python_exe = venv_dir / "Scripts" / "python.exe"
        pip_exe = venv_dir / "Scripts" / "pip.exe"
        streamlit_exe = venv_dir / "Scripts" / "streamlit.exe"
    else:
        python_exe = venv_dir / "bin" / "python"
        pip_exe = venv_dir / "bin" / "pip"
        streamlit_exe = venv_dir / "bin" / "streamlit"

    print("=" * 50)
    print("  AI Document Processor - Setup & Launch")
    print("=" * 50)
    print()

    # Step 1: Create virtual environment
    if not venv_dir.exists():
        print("[1/3] Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
        print("      Done.")
    else:
        print("[1/3] Virtual environment already exists.")

    # Step 2: Install dependencies
    print("[2/3] Installing dependencies...")
    subprocess.run(
        [str(pip_exe), "install", "-r", str(requirements), "--quiet"],
        check=True,
    )
    print("      Done.")

    # Step 3: Launch Streamlit
    print("[3/3] Launching Streamlit app...")
    print()
    print("=" * 50)
    print("  App will open at: http://localhost:8501")
    print("  Press Ctrl+C to stop the server")
    print("=" * 50)
    print()

    os.chdir(project_dir)
    subprocess.run([str(streamlit_exe), "run", "app.py"])


if __name__ == "__main__":
    main()
