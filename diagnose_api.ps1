# API Fetch Diagnostic Tool
# Run this to diagnose API fetch issues

Write-Host "=== AeroGuard API Diagnostic ===" -ForegroundColor Cyan
Write-Host ""

# Test 1: Check if backend is running
Write-Host "1. Testing backend health endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5
    Write-Host "   ✅ Backend is running" -ForegroundColor Green
    Write-Host "   Response: $($health | ConvertTo-Json -Compress)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Backend is NOT running or not accessible" -ForegroundColor Red
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "   SOLUTION: Start the backend server:" -ForegroundColor Yellow
    Write-Host "   cd packages\api" -ForegroundColor White
    Write-Host "   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor White
    exit 1
}

Write-Host ""

# Test 2: Check /ready endpoint
Write-Host "2. Testing /ready endpoint..." -ForegroundColor Yellow
try {
    $ready = Invoke-RestMethod -Uri "http://localhost:8000/ready" -Method Get -TimeoutSec 5
    Write-Host "   ✅ Ready endpoint responds" -ForegroundColor Green
    Write-Host "   Ready: $($ready.ready)" -ForegroundColor Gray
} catch {
    Write-Host "   ⚠️  Ready endpoint failed: $($_.Exception.Message)" -ForegroundColor Yellow
}

Write-Host ""

# Test 3: Check incidents endpoint
Write-Host "3. Testing /api/v1/incidents/ endpoint..." -ForegroundColor Yellow
try {
    $incidents = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/incidents/?limit=5" -Method Get -TimeoutSec 10
    Write-Host "   ✅ Incidents endpoint works" -ForegroundColor Green
    Write-Host "   Found $($incidents.incidents.Count) incidents" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Incidents endpoint failed" -ForegroundColor Red
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $statusCode = $_.Exception.Response.StatusCode.value__
        Write-Host "   Status Code: $statusCode" -ForegroundColor Red
    }
}

Write-Host ""

# Test 4: Check CORS headers
Write-Host "4. Testing CORS headers..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/incidents/?limit=1" -Method Get -TimeoutSec 5
    $corsHeader = $response.Headers['Access-Control-Allow-Origin']
    if ($corsHeader) {
        Write-Host "   ✅ CORS headers present" -ForegroundColor Green
        Write-Host "   Access-Control-Allow-Origin: $corsHeader" -ForegroundColor Gray
    } else {
        Write-Host "   ⚠️  CORS headers missing" -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ⚠️  Could not check CORS headers: $($_.Exception.Message)" -ForegroundColor Yellow
}

Write-Host ""

# Test 5: Check frontend proxy (if Vite is running)
Write-Host "5. Testing frontend proxy (http://localhost:5173/api/v1/health)..." -ForegroundColor Yellow
try {
    $proxyHealth = Invoke-RestMethod -Uri "http://localhost:5173/api/v1/health" -Method Get -TimeoutSec 5
    Write-Host "   ✅ Frontend proxy is working" -ForegroundColor Green
} catch {
    Write-Host "   ⚠️  Frontend proxy not accessible (Vite may not be running)" -ForegroundColor Yellow
    Write-Host "   This is OK if you're using direct API calls" -ForegroundColor Gray
}

Write-Host ""
Write-Host "=== Diagnostic Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Common Issues & Solutions:" -ForegroundColor Yellow
Write-Host "1. Backend not running → Start with: cd packages\api && python -m uvicorn main:app --reload" -ForegroundColor White
Write-Host "2. CORS errors → Check CORS_ORIGINS in .env or config" -ForegroundColor White
Write-Host "3. Port conflicts → Ensure port 8000 is available" -ForegroundColor White
Write-Host "4. Network errors → Check firewall/antivirus blocking localhost" -ForegroundColor White
