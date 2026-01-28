# PowerShell script to start the API server
# Run from root: .\start_api.ps1

Set-Location packages\api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
