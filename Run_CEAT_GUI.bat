@echo off
setlocal
title CEAT Smart QC+
cd /d "%~dp0"

set "PY=%~dp0.conda\python.exe"

if not exist "%PY%" (
    echo ERROR: CEAT Conda environment not found.
    pause
    exit /b 1
)

echo Validating CEAT configuration...

"%PY%" check_ceat_isolation.py --connect

if errorlevel 1 (
    echo ERROR: CEAT isolation validation failed.
    pause
    exit /b 1
)

echo.
echo OFFLINE GUI ONLY.
echo Disconnect industrial PLC, cameras and lasers.

choice /C YN /M "Confirm hardware is disconnected and Apollo is closed"

if errorlevel 2 exit /b 1

echo Starting CEAT Smart QC+...

"%PY%" GUI.py

set "EXIT_CODE=%errorlevel%"
pause
exit /b %EXIT_CODE%