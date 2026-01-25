# PowerShell script to test AeroGuard API endpoints
# Usage: .\test_api.ps1

$baseUrl = "http://localhost:8000"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "AeroGuard API Test Suite" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health Check
Write-Host "Test 1: Health Check" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✅ Health check passed" -ForegroundColor Green
    Write-Host "   Status: $($response.status)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Health check failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 2: Seed Incidents
Write-Host "Test 2: Seed Incidents" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/seed/incidents" -Method Post
    Write-Host "✅ Seed incidents passed" -ForegroundColor Green
    Write-Host "   Incidents created: $($response.incidents_created)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Seed incidents failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 3: List Incidents
Write-Host "Test 3: List Incidents" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/incidents?limit=10" -Method Get
    Write-Host "✅ List incidents passed" -ForegroundColor Green
    Write-Host "   Count: $($response.count)" -ForegroundColor Gray
    if ($response.incidents.Count -gt 0) {
        $incidentId = $response.incidents[0].incident_id
        Write-Host "   First incident ID: $incidentId" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ List incidents failed: $_" -ForegroundColor Red
    $incidentId = $null
}
Write-Host ""

# Test 4: Get Incident (if we have one)
if ($incidentId) {
    Write-Host "Test 4: Get Incident" -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/incidents/$incidentId" -Method Get
        Write-Host "✅ Get incident passed" -ForegroundColor Green
        Write-Host "   Title: $($response.incident.title)" -ForegroundColor Gray
        Write-Host "   Decision logs: $($response.decision_logs.Count)" -ForegroundColor Gray
    } catch {
        Write-Host "❌ Get incident failed: $_" -ForegroundColor Red
    }
    Write-Host ""
}

# Test 5: Ingest Beacon
Write-Host "Test 5: Ingest Beacon" -ForegroundColor Yellow
$beaconPayload = @{
    signals = @(
        @{
            signal_id = "sig_001"
            signal_type = "transaction"
            value = 0.85
            source = "blockchain"
        },
        @{
            signal_id = "sig_002"
            signal_type = "anomaly"
            value = 0.72
            source = "ml_model"
        }
    )
    sensor = @{
        temperature = 25.5
        motion_detected = $true
    }
    location = @{
        lat = 37.7749
        lng = -122.4194
        label = "San Francisco"
    }
    timestamp = "2024-01-24T10:30:00Z"
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/ingest/beacon" -Method Post -Body $beaconPayload -ContentType "application/json"
    Write-Host "✅ Ingest beacon passed" -ForegroundColor Green
    $newIncidentId = $response.incident.id
    Write-Host "   New incident ID: $newIncidentId" -ForegroundColor Gray
    Write-Host "   Recommended action: $($response.decisionBundle.recommendedAction)" -ForegroundColor Gray
    Write-Host "   Models agree: $($response.decisionBundle.consensus.modelsAgree)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Ingest beacon failed: $_" -ForegroundColor Red
    $newIncidentId = $null
}
Write-Host ""

# Test 6: Request Evidence (if we have an incident)
if ($newIncidentId) {
    Write-Host "Test 6: Request Evidence" -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/incidents/$newIncidentId/actions/request-evidence" -Method Post
        Write-Host "✅ Request evidence passed" -ForegroundColor Green
        Write-Host "   Status: $($response.status)" -ForegroundColor Gray
    } catch {
        Write-Host "❌ Request evidence failed: $_" -ForegroundColor Red
    }
    Write-Host ""
}

# Test 7: Dispatch (if we have an incident)
if ($newIncidentId) {
    Write-Host "Test 7: Dispatch Responder" -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/incidents/$newIncidentId/actions/dispatch" -Method Post
        Write-Host "✅ Dispatch passed" -ForegroundColor Green
        Write-Host "   Status: $($response.status)" -ForegroundColor Gray
        Write-Host "   Call ID: $($response.dispatch_result.call_id)" -ForegroundColor Gray
    } catch {
        Write-Host "❌ Dispatch failed: $_" -ForegroundColor Red
    }
    Write-Host ""
}

# Test 8: Freeze (if we have an incident)
if ($newIncidentId) {
    Write-Host "Test 8: Freeze Donation Flow" -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/incidents/$newIncidentId/actions/freeze" -Method Post
        Write-Host "✅ Freeze passed" -ForegroundColor Green
        Write-Host "   Status: $($response.status)" -ForegroundColor Gray
        Write-Host "   TX ID: $($response.freeze_result.tx_id)" -ForegroundColor Gray
    } catch {
        Write-Host "❌ Freeze failed: $_" -ForegroundColor Red
        Write-Host "   (This is expected if consensus not met)" -ForegroundColor Gray
    }
    Write-Host ""
}

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Test Suite Complete" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

