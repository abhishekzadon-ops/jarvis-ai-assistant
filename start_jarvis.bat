@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo === JARVIS LAUNCHER ===
echo 1. Laptop Voice + Text Assistant (jarvis.py)
echo 2. Mobile Hub Server (server.py)
set /p choice=Choose 1 or 2: 
if "%choice%"=="2" (
    uvicorn server:app --host 0.0.0.0 --port 8000
) else (
    python jarvis.py
)
pause