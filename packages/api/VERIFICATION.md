# Backend Stability and Realtime Correctness - Verification Commands

## Summary of Changes

### Step 1: Health and Ready Endpoints ✓
- **Fixed**: `/health` and `/ready` endpoints now have strict timeouts and never hang
- **Changes**:
  - `/health`: Returns immediately without any dependencies
  - `/ready`: All health checks wrapped in `asyncio.wait_for()` with 2s timeout
  - Solana health check also has 2s timeout

### Step 2: Incidents Endpoint and OPTIONS ✓
- **Fixed**: `/api/v1/incidents/` endpoint never hangs
- **Changes**:
  - All MongoDB queries wrapped in `asyncio.wait_for()` with 5s timeout
  - Returns 504 Gateway Timeout if query exceeds timeout
  - OPTIONS preflight handled by new `CORSOptionsMiddleware` with immediate response

### Step 3: WebSocket Manager Stability ✓
- **Fixed**: WebSocket manager implemented with connection tracking and 1s broadcast guarantee
- **Changes**:
  - Created `WebSocketManager` class with connection tracking
  - Broadcast queue processor ensures messages delivered within 1s
  - Each connection has 500ms timeout for individual sends
  - Manager tracks active connections count

### Step 4: E2E Tests ✓
- **Added**: Comprehensive E2E tests in `packages/api/tests/test_e2e.py`
- **Tests**:
  - Health/Ready endpoint performance
  - OPTIONS preflight timing
  - Incidents endpoint timeout protection
  - WebSocket broadcast timing (< 1s)
  - Full flow: incidents + WS + triage + audit + elevenlabs

## Verification Commands

### Prerequisites
```bash
# Make sure API server is running
cd packages/api
# Start server (in another terminal)
# python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### Step 1: Verify Health and Ready Endpoints

```bash
# Test /health (should return < 200ms)
curl -w "\nTime: %{time_total}s\n" http://127.0.0.1:8000/health

# Test /ready (should return < 3s)
curl -w "\nTime: %{time_total}s\n" http://127.0.0.1:8000/ready

# Or use Python verification script
cd packages/api
python verify_stability.py
```

### Step 2: Verify Incidents Endpoint and OPTIONS

```bash
# Test OPTIONS preflight (should return < 500ms)
curl -X OPTIONS -w "\nTime: %{time_total}s\n" \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: GET" \
  http://127.0.0.1:8000/api/v1/incidents/

# Test GET /api/v1/incidents/ (should return < 6s)
curl -w "\nTime: %{time_total}s\n" http://127.0.0.1:8000/api/v1/incidents/?limit=10

# Test POST /api/v1/incidents/ (should return < 6s)
curl -X POST -H "Content-Type: application/json" \
  -d '{"incident_id":"test_001","title":"Test","status":"new","severity":"high"}' \
  -w "\nTime: %{time_total}s\n" \
  http://127.0.0.1:8000/api/v1/incidents/
```

### Step 3: Verify WebSocket Broadcasts

```bash
# Run E2E tests (includes WebSocket broadcast timing test)
cd packages/api
pytest tests/test_e2e.py::test_websocket_real_time_events -v

# Or use Python verification script
python verify_stability.py
```

### Step 4: Verify Full E2E Flow

```bash
# Run all E2E tests
cd packages/api
pytest tests/test_e2e.py -v

# Run comprehensive flow test
pytest tests/test_e2e.py::test_full_flow_incidents_ws_triage_audit_elevenlabs -v -s

# Or use Python verification script
python verify_stability.py
```

## Quick Verification (All Steps)

```bash
cd packages/api

# Option 1: Run verification script
python verify_stability.py

# Option 2: Run pytest E2E tests
pytest tests/test_e2e.py -v

# Option 3: Manual curl tests
# Health
curl http://127.0.0.1:8000/health

# Ready
curl http://127.0.0.1:8000/ready

# OPTIONS
curl -X OPTIONS http://127.0.0.1:8000/api/v1/incidents/

# Incidents
curl http://127.0.0.1:8000/api/v1/incidents/?limit=5
```

## Expected Results

### Step 1: Health/Ready
- `/health` returns `{"status": "alive"}` in < 200ms
- `/ready` returns status with system dependencies in < 3s

### Step 2: Incidents/OPTIONS
- OPTIONS returns 200 with CORS headers in < 500ms
- GET `/api/v1/incidents/` returns incidents list in < 6s
- POST `/api/v1/incidents/` creates incident in < 6s

### Step 3: WebSocket Broadcasts
- WebSocket connects successfully
- When incident created, WS receives `incident_created` event within 1s
- Manager tracks active connections correctly

### Step 4: E2E Flow
- Incident creation triggers WS broadcast
- Triage creates incident and audit entry
- ElevenLabs alert generation works (or returns appropriate error)

## Production Mode Requirements

When running in `MODE=PROD_REALTIME`:
- No mocks allowed - all services must be real
- Missing API keys cause startup failure (fail fast)
- All timeouts are enforced strictly
- WebSocket broadcasts guaranteed within 1s

## Files Modified

1. `packages/api/main.py` - Added timeouts to `/ready`, fixed WebSocket manager reference
2. `packages/api/routers/incidents.py` - Added timeouts to DB queries
3. `packages/api/routers/websocket.py` - Implemented WebSocketManager with broadcast queue
4. `packages/api/services/solana_service.py` - Added timeout to health_check
5. `packages/api/middleware/cors_options.py` - New middleware for OPTIONS handling
6. `packages/api/tests/test_e2e.py` - Enhanced E2E tests
7. `packages/api/verify_stability.py` - Verification script

## Notes

- All timeouts are conservative to prevent hanging
- WebSocket manager uses a queue-based broadcast system for reliability
- E2E tests can run against mock or real services
- Production mode enforces strict validation (no mocks)
