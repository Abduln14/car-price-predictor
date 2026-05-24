@echo off
title CarValue Pro Launcher
color 0b
echo ==========================================
echo       CARVALUE PRO: AI PREDICTOR
echo ==========================================
echo [STATUS] Initializing engine...
echo [STATUS] Launching in Brave Browser...
echo.

python run_app.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Failed to start the application.
    echo Please ensure Python and Streamlit are installed.
    pause
)
