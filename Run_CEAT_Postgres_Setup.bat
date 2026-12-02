@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" (echo CEAT .venv not found. Create and install dependencies first. & exit /b 1)
"%PY%" check_ceat_isolation.py --connect
if errorlevel 1 exit /b 1
"%PY%" tools\create_postgres_schema.py
if errorlevel 1 exit /b 1
"%PY%" tools\check_postgres_connection.py
if errorlevel 1 exit /b 1
"%PY%" tools\check_postgres_phase5.py
if errorlevel 1 exit /b 1
echo CEAT PostgreSQL schema checks completed. No MongoDB migration run.
exit /b 0
