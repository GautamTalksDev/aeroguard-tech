# AeroGuard Demo Script
# Automates setup and provides demo steps

param(
    [switch]$SkipSeed = $false,
    [switch]$SkipTriage = $false
)

$ErrorActionPreference = "Continue"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AeroGuard Demo Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "packages")) {
    Write-Host "Error: Must run from project root directory" -ForegroundColor Red
    exit 1
}

# Step 1: Check dependencies
Write-Host "[1/6] Checking dependencies..." -ForegroundColor Yellow
$pythonCheck = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ Python: $pythonCheck" -ForegroundColor Green

$nodeCheck = node --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Node.js not found" -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ Node.js: $nodeCheck" -ForegroundColor Green

# Step 2: Install dependencies (if needed)
Write-Host ""
Write-Host "[2/6] Checking dependencies installation..." -ForegroundColor Yellow

if (-not (Test-Path "packages/api/venv")) {
    Write-Host "  Installing Python dependencies..." -ForegroundColor Yellow
    cd packages/api
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    cd ../..
    Write-Host "  [OK] Python dependencies installed" -ForegroundColor Green
} else {
    Write-Host "  [OK] Python dependencies already installed" -ForegroundColor Green
}

if (-not (Test-Path "packages/dashboard/node_modules")) {
    Write-Host "  Installing Node.js dependencies..." -ForegroundColor Yellow
    cd packages/dashboard
    npm install
    cd ../..
    Write-Host "  [OK] Node.js dependencies installed" -ForegroundColor Green
} else {
    Write-Host "  [OK] Node.js dependencies already installed" -ForegroundColor Green
}

# Step 3: Start API server
Write-Host ""
Write-Host "[3/6] Starting API server..." -ForegroundColor Yellow

$apiProcess = $null
try {
    cd packages/api
    if (Test-Path "venv") {
        .\venv\Scripts\Activate.ps1
    }
    
    # Start API in background
    $apiJob = Start-Job -ScriptBlock {
        Set-Location $using:PWD
        if (Test-Path "venv\Scripts\Activate.ps1") {
            .\venv\Scripts\Activate.ps1
        }
        python -m uvicorn main:app --reload --port 8000
    }
    
    cd ../..
    
    # Wait for API to be ready
    Write-Host "  Waiting for API to start..." -ForegroundColor Yellow
    $maxWait = 30
    $waited = 0
    while ($waited -lt $maxWait) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                Write-Host "  [OK] API server running on http://localhost:8000" -ForegroundColor Green
                break
            }
        } catch {
            Start-Sleep -Seconds 1
            $waited++
        }
    }
    
    if ($waited -ge $maxWait) {
        Write-Host "  [WARN] API server may not be ready yet" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  [FAIL] Failed to start API server: $_" -ForegroundColor Red
    exit 1
}

# Step 4: Start Dashboard
Write-Host ""
Write-Host "[4/6] Starting Dashboard..." -ForegroundColor Yellow

$dashboardProcess = $null
try {
    cd packages/dashboard
    
    # Start dashboard in background
    $dashboardJob = Start-Job -ScriptBlock {
        Set-Location $using:PWD
        npm run dev
    }
    
    cd ../..
    
    # Wait for dashboard to be ready
    Write-Host "  Waiting for dashboard to start..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    Write-Host "  [OK] Dashboard starting on http://localhost:5173" -ForegroundColor Green
} catch {
    Write-Host "  [FAIL] Failed to start dashboard: $_" -ForegroundColor Red
}

# Step 5: Seed data
if (-not $SkipSeed) {
    Write-Host ""
    Write-Host "[5/6] Seeding incidents and signals..." -ForegroundColor Yellow
    
    Start-Sleep -Seconds 3  # Give API more time to be ready
    
    try {
        $seedResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/seed/incidents" -Method POST -ContentType "application/json"
        Write-Host "  [OK] Seeded $($seedResponse.incidents_seeded) incidents" -ForegroundColor Green
        
        foreach ($result in $seedResponse.results) {
            if ($result.status -eq "success") {
                Write-Host "    [OK] $($result.incident_id): $($result.signals_inserted) signals" -ForegroundColor Green
            } else {
                Write-Host "    [FAIL] $($result.incident_id): $($result.error)" -ForegroundColor Red
            }
        }
    } catch {
        Write-Host "  [WARN] Seed failed (may already exist): $_" -ForegroundColor Yellow
        Write-Host "    You can seed manually: POST http://localhost:8000/api/v1/seed/incidents" -ForegroundColor Yellow
    }
} else {
    Write-Host ""
    Write-Host "[5/6] Skipping seed (SkipSeed flag set)" -ForegroundColor Yellow
}

# Step 6: Run triage for each incident
if (-not $SkipTriage) {
    Write-Host ""
    Write-Host "[6/6] Running triage analysis for each incident..." -ForegroundColor Yellow
    
    $incidents = @(
        @{
            id = "inc_conflict_001"
            signals = @(
                @{signal_id="sig_security_001"; signal_type="security"; value=0.9; source="security_monitor"; source_trust=0.95; timestamp=(Get-Date).AddMinutes(-30).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_conflict_001"}}
                @{signal_id="sig_security_002"; signal_type="security"; value=0.85; source="security_monitor"; source_trust=0.95; timestamp=(Get-Date).AddMinutes(-28).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_conflict_001"}}
                @{signal_id="sig_ops_001"; signal_type="operational"; value=-0.7; source="ops_team"; source_trust=0.85; timestamp=(Get-Date).AddMinutes(-35).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_conflict_001"}}
                @{signal_id="sig_ops_002"; signal_type="operational"; value=-0.6; source="ops_team"; source_trust=0.85; timestamp=(Get-Date).AddMinutes(-32).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_conflict_001"}}
            )
            context = @{timeframe="intraday"; domain="security"; priority="high"}
        },
        @{
            id = "inc_lowconf_002"
            signals = @(
                @{signal_id="sig_market_001"; signal_type="market"; value=0.4; source="market_data_feed"; source_trust=0.7; timestamp=(Get-Date).AddHours(-2).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_lowconf_002"}}
                @{signal_id="sig_market_002"; signal_type="market"; value=0.35; source="market_data_feed"; source_trust=0.7; timestamp=(Get-Date).AddHours(-1).AddMinutes(-50).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_lowconf_002"}}
                @{signal_id="sig_technical_001"; signal_type="technical"; value=0.42; source="technical_analysis"; source_trust=0.75; timestamp=(Get-Date).AddHours(-1).AddMinutes(-30).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_lowconf_002"}}
                @{signal_id="sig_sentiment_001"; signal_type="sentiment"; value=0.35; source="sentiment_engine"; source_trust=0.6; timestamp=(Get-Date).AddHours(-1).AddMinutes(-10).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_lowconf_002"}}
            )
            context = @{timeframe="daily"; domain="trading"; priority="medium"}
        },
        @{
            id = "inc_scam_003"
            signals = @(
                @{signal_id="sig_security_004"; signal_type="security"; value=0.85; source="fraud_detection"; source_trust=0.9; timestamp=(Get-Date).AddMinutes(-15).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_scam_003"; wallet_address="7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"}}
                @{signal_id="sig_security_005"; signal_type="security"; value=0.8; source="fraud_detection"; source_trust=0.9; timestamp=(Get-Date).AddMinutes(-14).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_scam_003"; wallet_address="7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"}}
                @{signal_id="sig_financial_002"; signal_type="financial"; value=0.7; source="transaction_monitor"; source_trust=0.8; timestamp=(Get-Date).AddMinutes(-12).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_scam_003"; wallet_address="7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"}}
                @{signal_id="sig_custom_001"; signal_type="custom"; value=0.8; source="source_reputation_db"; source_trust=0.4; timestamp=(Get-Date).AddMinutes(-10).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); metadata=@{incident_id="inc_scam_003"}}
            )
            context = @{timeframe="realtime"; domain="security"; priority="high"}
        }
    )
    
    foreach ($incident in $incidents) {
        Write-Host "  Processing $($incident.id)..." -ForegroundColor Yellow
        
        try {
            $triageRequest = @{
                request_id = "triage_$($incident.id)"
                signals = $incident.signals
                context = $incident.context
            }
            
            $jsonBody = $triageRequest | ConvertTo-Json -Depth 10
            $triageResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/triage/triage/request" -Method POST -Body $jsonBody -ContentType "application/json"
            Write-Host "    [OK] Triage completed: confidence=$([math]::Round($triageResponse.confidence, 2)), conflict=$([math]::Round($triageResponse.conflict_score, 2))" -ForegroundColor Green
        } catch {
            Write-Host "    [WARN] Triage failed (will run in dashboard): $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host ""
    Write-Host "[6/6] Skipping triage (SkipTriage flag set)" -ForegroundColor Yellow
}

# Open dashboard
Write-Host ""
Write-Host "Opening dashboard in browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
Start-Process "http://localhost:5173"

# Print demo steps
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  DEMO STEPS FOR PRESENTER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. DASHBOARD OVERVIEW" -ForegroundColor Yellow
Write-Host "   - Show WebSocket connection status (top right)" -ForegroundColor White
Write-Host "   - Show Blink demo buttons (Approve Freeze / Donate Mission)" -ForegroundColor White
Write-Host ""
Write-Host "2. SEEDED INCIDENTS" -ForegroundColor Yellow
Write-Host "   - 3 incidents have been seeded:" -ForegroundColor White
Write-Host "     • inc_conflict_001: High conflict (login anomaly vs maintenance)" -ForegroundColor White
Write-Host "     • inc_lowconf_002: Low confidence (needs evidence)" -ForegroundColor White
Write-Host "     • inc_scam_003: Scam attempt (suspicious wallet)" -ForegroundColor White
Write-Host ""
Write-Host "3. TRIAGE ANALYSIS" -ForegroundColor Yellow
Write-Host "   - Create a triage request with signals from an incident" -ForegroundColor White
Write-Host "   - Show Gemini triage agent with function calling" -ForegroundColor White
Write-Host "   - Show critique agent second pass: risks, alternatives, evidence" -ForegroundColor White
Write-Host "   - Show multimodal support (evidence_image_base64 optional)" -ForegroundColor White
Write-Host ""
Write-Host "4. D3 VISUALIZATIONS" -ForegroundColor Yellow
Write-Host "   - Uncertainty Visualization: confidence/uncertainty bars" -ForegroundColor White
Write-Host "   - Competing Signals: force-directed graph" -ForegroundColor White
Write-Host "   - Signal Graph Network: nodes grouped by supportive/conflicting" -ForegroundColor White
Write-Host "   - What-If Reprioritization: slider-based ranking changes" -ForegroundColor White
Write-Host ""
Write-Host "5. UNCERTAINTY PANEL" -ForegroundColor Yellow
Write-Host "   - Show confidence vs conflict_score vs missing_evidence_count" -ForegroundColor White
Write-Host "   - Adjust Analyst Confidence Override slider" -ForegroundColor White
Write-Host "   - Run What-If Analysis to see ranking changes" -ForegroundColor White
Write-Host ""
Write-Host "6. WHAT-IF WEIGHT CONTROL" -ForegroundColor Yellow
Write-Host "   - Adjust impact_weight, urgency_weight, confidence_weight, conflict_penalty" -ForegroundColor White
Write-Host "   - Watch ranked incident list reorder live" -ForegroundColor White
Write-Host "   - Show rank change arrows and explanations" -ForegroundColor White
Write-Host ""
Write-Host "7. ANALYST ACTIONS" -ForegroundColor Yellow
Write-Host "   - Click Investigate, Ignore, or Escalate" -ForegroundColor White
Write-Host "   - Show decision written to MongoDB" -ForegroundColor White
Write-Host "   - Click Freeze Flow (requires badge)" -ForegroundColor White
Write-Host "   - Show badge verification and Solana transfer hook" -ForegroundColor White
Write-Host ""
Write-Host "8. AUDIT TRAIL" -ForegroundColor Yellow
Write-Host "   - Show audit records with Solana transaction signatures" -ForegroundColor White
Write-Host "   - Show rationale for each action" -ForegroundColor White
Write-Host "   - Click record to see full details" -ForegroundColor White
Write-Host ""
Write-Host "9. MONGODB FEATURES" -ForegroundColor Yellow
Write-Host "   - GET /health/db - Show collections and indexes" -ForegroundColor White
Write-Host "   - Time-series collection (signals_ts)" -ForegroundColor White
Write-Host "   - TTL indexes (24h expiration)" -ForegroundColor White
Write-Host "   - Vector search: GET /incidents/{id}/similar?k=5" -ForegroundColor White
Write-Host ""
Write-Host "10. CHANGE STREAMS" -ForegroundColor Yellow
Write-Host "    - WebSocket connection at /ws" -ForegroundColor White
Write-Host "    - Create incident via API, see live update in dashboard" -ForegroundColor White
Write-Host "    - Show mode: Change Streams vs Polling" -ForegroundColor White
Write-Host ""
Write-Host "11. SOLANA FEATURES" -ForegroundColor Yellow
Write-Host "    - Badge verification: POST /api/v1/auth/verify-badge" -ForegroundColor White
Write-Host "    - Transfer hook: setup-whitelist.ts and attempt_transfer.ts" -ForegroundColor White
Write-Host "    - Blink demo: Click Open Blink buttons" -ForegroundColor White
Write-Host ""
Write-Host "12. API ENDPOINTS TO DEMONSTRATE" -ForegroundColor Yellow
Write-Host "    - POST /api/v1/triage/triage/request (with evidence_image_base64)" -ForegroundColor White
Write-Host "    - POST /api/v1/triage/function-call (freeze/escalate with badge)" -ForegroundColor White
Write-Host "    - GET /api/v1/incidents/{id}/similar?k=5 (vector search)" -ForegroundColor White
Write-Host "    - POST /api/v1/analyst/decide (investigate/ignore/escalate)" -ForegroundColor White
Write-Host "    - POST /api/v1/analyst/freeze-flow (requires badge)" -ForegroundColor White
Write-Host "    - GET /api/v1/audit/records (audit trail)" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Demo is ready!" -ForegroundColor Green
Write-Host "  API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "  Dashboard: http://localhost:5173" -ForegroundColor Cyan
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 10
    }
} finally {
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    if ($apiJob) {
        Stop-Job $apiJob
        Remove-Job $apiJob
    }
    if ($dashboardJob) {
        Stop-Job $dashboardJob
        Remove-Job $dashboardJob
    }
    Write-Host "Services stopped." -ForegroundColor Green
}

