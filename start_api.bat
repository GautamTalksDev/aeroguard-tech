@echo off
REM Quick start script for Windows
REM Run this from the root directory: .\start_api.bat

cd packages\api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
