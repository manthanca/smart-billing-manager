@echo off
title Smart Billing Manager
echo Starting Smart Billing Manager...
cd /d "%~dp0"
python smart_billing_manager.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application encountered an error. Press any key to exit.
    pause
)
