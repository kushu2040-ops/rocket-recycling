@echo off
:: ──────────────────────────────────────────────────────────────────────────────
:: launch.bat  –  Launch the Rocket Recycling app
:: ──────────────────────────────────────────────────────────────────────────────
title Rocket Recycling
cd /d "%~dp0"

:: activate venv if it exists
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

python app.py
if errorlevel 1 pause
