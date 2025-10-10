@echo off
chcp 65001 >nul
title BODET Network Server
echo ==================================
echo    BODET Network Interface
echo ==================================
cd /d "%~dp0"
python bodet-network.py
echo.
echo Server has stopped. Press any key to close...
pause >nul