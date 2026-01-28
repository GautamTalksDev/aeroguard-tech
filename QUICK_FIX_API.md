# API Fetch Failed - Quick Fix Guide

## Step 1: Check if Backend is Running

Open a new terminal and run:
```powershell
# Check if backend is responding
Invoke-RestMethod -Uri "http://localhost:8000/health" -ErrorAction SilentlyContinue
```

If you get an error, the backend is NOT running.

## Step 2: Start the Backend Server

```powershell
cd packages\api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

## Step 3: Start the Frontend (if not already running)

In another terminal:
```powershell
cd packages\dashboard
npm run dev
```

## Step 4: Verify Everything Works

1. **Backend Health**: http://localhost:8000/health
2. **Frontend**: http://localhost:5173
3. **API Endpoint**: http://localhost:8000/api/v1/incidents/

## Common Issues

### Issue: "Failed to fetch" or "Network error"
**Cause**: Backend server not running
**Fix**: Start backend (Step 2)

### Issue: "CORS policy blocked"
**Cause**: CORS configuration issue
**Fix**: 
- Check `packages/api/.env` has `CORS_ORIGINS=http://localhost:5173`
- Restart backend server

### Issue: "Connection refused"
**Cause**: Backend crashed or port conflict
**Fix**:
- Check backend logs for errors
- Check if port 8000 is in use: `netstat -ano | findstr :8000`
- Kill conflicting process or use different port

### Issue: "500 Internal Server Error"
**Cause**: Backend error (check backend logs)
**Fix**: Look at backend terminal for error messages

## Quick Test Script

Run this to test everything:
```powershell
# Test backend
Write-Host "Testing backend..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health"
    Write-Host "✅ Backend is running" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend is NOT running" -ForegroundColor Red
    Write-Host "Start it with: cd packages\api && python -m uvicorn main:app --reload" -ForegroundColor Yellow
}

# Test API endpoint
Write-Host "`nTesting API endpoint..." -ForegroundColor Yellow
try {
    $incidents = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/incidents/?limit=1"
    Write-Host "✅ API endpoint works" -ForegroundColor Green
} catch {
    Write-Host "❌ API endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
}
```

## Still Not Working?

1. Check browser console (F12) for specific error messages
2. Check backend terminal for error logs
3. Run diagnostic: `.\diagnose_api.ps1`
4. Verify both servers are running:
   - Backend: http://localhost:8000/health
   - Frontend: http://localhost:5173
