# How to Restart the Server

## If Server is Stuck/Hanging:

1. **Kill the stuck process:**
   ```powershell
   # Find the process
   Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process -Force
   
   # Or kill by port
   netstat -ano | findstr :8000
   # Then kill the PID shown (replace XXXX with the PID)
   taskkill /PID XXXX /F
   ```

2. **Restart the API server:**
   ```powershell
   cd packages/api
   python -m uvicorn main:app --reload --port 8000
   ```

3. **Verify it's working:**
   ```powershell
   curl.exe http://localhost:8000/health
   curl.exe http://localhost:8000/api/v1/incidents/?limit=1
   ```

## Current Configuration:
- `USE_MOCK_MONGODB=true` - No database connections
- Endpoint returns immediately with empty array
- No blocking operations

