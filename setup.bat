@echo off
:: ──────────────────────────────────────────────────────────────────────────────
:: setup.bat  –  One-click environment setup for Rocket Recycling App
:: Run this once before launching app.py
:: ──────────────────────────────────────────────────────────────────────────────
title Rocket Recycling - Setup

echo.
echo  =========================================================
echo   ROCKET RECYCLING  -  Environment Setup
echo  =========================================================
echo.

:: Check Python version
python --version
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.9+ and add it to PATH.
    pause
    exit /b 1
)

:: Upgrade pip
echo [1/5] Upgrading pip...
python -m pip install --upgrade pip

:: Install PyTorch with CUDA 12.1 (for RTX 3050)
echo [2/5] Installing PyTorch (CUDA 12.1 for RTX 3050)...
echo       This downloads ~2GB - please wait...
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

:: If CUDA install fails, fall back to CPU version
if errorlevel 1 (
    echo [WARN] CUDA build unavailable, installing CPU-only PyTorch...
    python -m pip install torch torchvision
)

:: Install GUI and other dependencies
echo [3/5] Installing GUI dependencies...
python -m pip install PyQt6 "pyqtgraph>=0.13.7" "numpy==1.26.4" opencv-python matplotlib

:: Generate icon
echo [4/5] Generating app icon...
python generate_icon.py

:: Verify
echo [5/5] Verifying installation...
python -c "import torch; print('PyTorch:', torch.__version__, '| CUDA:', torch.cuda.is_available())"
python -c "from PyQt6.QtWidgets import QApplication; print('PyQt6: OK')"
python -c "import pyqtgraph; print('pyqtgraph:', pyqtgraph.__version__)"
python -c "import cv2; print('OpenCV:', cv2.__version__)"
python -c "import numpy; print('NumPy:', numpy.__version__)"

echo.
echo  =========================================================
echo   Setup complete!  Run:  launch.bat  to start the app.
echo  =========================================================
echo.
pause
