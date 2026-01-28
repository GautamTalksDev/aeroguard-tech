@echo off
REM Quick script to ingest CSV datasets and create incidents
REM Run this after starting the API server

echo ================================================================================
echo CSV Dataset Ingestion - Creating Incidents from CSV Files
echo ================================================================================
echo.
echo This will:
echo   1. Load SOC_challenge_datasheet_1.csv and SOC_challenge_datasheet_2.csv
echo   2. Ingest all signals
echo   3. Group signals by time window
echo   4. Trigger triage to create incidents
echo.
echo Make sure the API server is running on http://localhost:8000
echo.
pause

cd packages\api
python ingest_csv_datasets.py

pause
