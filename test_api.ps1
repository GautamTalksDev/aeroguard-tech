# Quick Test Script for AeroGuard.tech (PowerShell)
# Run this after starting the server with: npm run dev

Write-Host "Testing AeroGuard.tech API..." -ForegroundColor Cyan

# Test 1: Health endpoint
Write-Host "`n1. Testing /health..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ Health check passed" -ForegroundColor Green
    $health | ConvertTo-Json
} catch {
    Write-Host "❌ Health check failed: $_" -ForegroundColor Red
}

# Test 2: Ready endpoint
Write-Host "`n2. Testing /ready..." -ForegroundColor Yellow
try {
    $ready = Invoke-RestMethod -Uri "http://localhost:8000/ready" -Method Get
    Write-Host "✅ Ready check passed" -ForegroundColor Green
    $ready | ConvertTo-Json
} catch {
    Write-Host "❌ Ready check failed: $_" -ForegroundColor Red
}

# Test 3: Create incident
Write-Host "`n3. Creating test incident..." -ForegroundColor Yellow
try {
    $incidentBody = @{
        title = "Test Incident - PowerShell"
        description = "Testing audio generation and WebSocket"
        severity = "critical"
        type = "fire"
        location = @{
            latitude = 45.4215
            longitude = -75.6972
        }
    } | ConvertTo-Json

    $incident = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/incidents/" -Method Post -Body $incidentBody -ContentType "application/json"
    Write-Host "✅ Incident created: $($incident.incident_id)" -ForegroundColor Green
    $incidentId = $incident.incident_id
    
    # Test 4: Check audio
    Write-Host "`n4. Testing audio endpoint for incident: $incidentId" -ForegroundColor Yellow
    try {
        $audioResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/audio/play/$incidentId" -Method Get
        Write-Host "✅ Audio endpoint accessible (Status: $($audioResponse.StatusCode))" -ForegroundColor Green
    } catch {
        Write-Host "⚠️  Audio endpoint check: $_" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Incident creation failed: $_" -ForegroundColor Red
}

# Test 5: List incidents
Write-Host "`n5. Testing GET /api/v1/incidents/..." -ForegroundColor Yellow
try {
    $incidents = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/incidents/?limit=5" -Method Get
    Write-Host "✅ Retrieved $($incidents.incidents.Count) incidents" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to retrieve incidents: $_" -ForegroundColor Red
}

# Test 6: Metrics
Write-Host "`n6. Testing /metrics..." -ForegroundColor Yellow
try {
    $metrics = Invoke-RestMethod -Uri "http://localhost:8000/metrics" -Method Get
    Write-Host "✅ Metrics retrieved" -ForegroundColor Green
    Write-Host "Total requests: $($metrics.requests.total)" -ForegroundColor Cyan
} catch {
    Write-Host "❌ Metrics check failed: $_" -ForegroundColor Red
}

Write-Host "`n✅ All API tests complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Open http://localhost:5173 in your browser" -ForegroundColor White
Write-Host "2. Navigate to SOC Dashboard" -ForegroundColor White
Write-Host "3. Click 'Seed Incidents' button" -ForegroundColor White
Write-Host "4. Watch for:" -ForegroundColor White
Write-Host "   - Audio playing automatically" -ForegroundColor Gray
Write-Host "   - Map markers appearing" -ForegroundColor Gray
Write-Host "   - WebSocket messages in browser console (F12)" -ForegroundColor Gray
