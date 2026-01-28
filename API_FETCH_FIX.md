# Quick Fix for API Fetch Failures

## Common Causes & Solutions

### 1. Backend Server Not Running
**Symptom**: `Failed to fetch` or `Network error`

**Fix**:
```powershell
# Start the backend server
cd packages\api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Import Errors (New Audio Service)
**Symptom**: Server crashes on startup

**Fix**: Check if all imports work:
```powershell
cd packages\api
python -c "from services.audio_generation_service import AudioGenerationService; print('OK')"
```

### 3. CORS Issues
**Symptom**: `CORS policy blocked` errors in browser console

**Fix**: Ensure CORS origins include your frontend URL:
- Check `packages/api/.env` or environment variables
- Default should include `http://localhost:5173`

### 4. Port Conflicts
**Symptom**: `Address already in use` error

**Fix**: 
- Check if port 8000 is already in use: `netstat -ano | findstr :8000`
- Kill the process or use a different port

### 5. Frontend Proxy Issues
**Symptom**: API calls go to wrong URL

**Fix**: 
- Ensure Vite dev server is running: `cd packages/dashboard && npm run dev`
- Check `vite.config.ts` proxy configuration

## Quick Diagnostic

Run the diagnostic script:
```powershell
.\diagnose_api.ps1
```

## Manual Test

Test the API directly:
```powershell
# Test health endpoint
Invoke-RestMethod -Uri "http://localhost:8000/health"

# Test incidents endpoint  
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/incidents/?limit=5"
```

## If Server Won't Start

Check for errors:
```powershell
cd packages\api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 2>&1 | Select-Object -First 50
```

Look for:
- Import errors
- Missing dependencies
- Configuration errors
- Port conflicts
