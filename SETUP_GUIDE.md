# AeroGuard Tech - Complete Setup & Verification Guide

## Quick Start

### Option 1: Use npm script (Recommended)
```bash
npm run dev
```
This starts both API and Dashboard concurrently.

### Option 2: Use startup script
```bash
# Windows
start_all.bat

# Or manually:
python start_all.py
```

### Option 3: Manual startup
```bash
# Terminal 1: Start API
cd packages/api
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2: Start Dashboard
cd packages/dashboard
npm run dev
```

## Verification

After starting, verify everything works:

```bash
cd packages/api
python verify_stability.py
```

## All API Endpoints Used by Buttons

### Incident Actions
- ✅ `POST /api/v1/incidents/{id}/actions/dispatch` - Dispatch responder
- ✅ `POST /api/v1/incidents/{id}/actions/request-evidence` - Request evidence
- ✅ `POST /api/v1/incidents/{id}/actions/freeze` - Freeze donation flow
- ✅ `PATCH /api/v1/incidents/{id}/status` - Update incident status
- ✅ `GET /api/v1/incidents/{id}` - Get incident details

### Decision Bundles
- ✅ `POST /api/v1/decision-bundles/` - Create decision bundle
- ✅ `GET /api/v1/decision-bundles/{id}` - Get decision bundle
- ✅ `POST /api/v1/decision-bundles/{id}/dispatch` - Dispatch via bundle
- ✅ `POST /api/v1/decision-bundles/{id}/freeze` - Freeze via bundle
- ✅ `POST /api/v1/decision-bundles/{id}/request-evidence` - Request evidence via bundle

### Triage & Analysis
- ✅ `POST /api/v1/triage/request` - Run triage analysis
- ✅ `POST /api/v1/decisions/analyze` - Analyze decisions
- ✅ `POST /api/v1/whatif/analyze` - What-if analysis
- ✅ `POST /api/v1/analyst/decide` - Analyst decision

### Audit & Logging
- ✅ `GET /api/v1/audit/records` - Get audit records
- ✅ `GET /api/v1/incidents/{id}` - Get incident with decision logs

### Audio Alerts
- ✅ `POST /api/v1/audio/generate/{incident_id}` - Generate audio alert

### Blink Demo
- ✅ `GET /api/v1/blink/demo/{action_type}` - Blink demo page

### Settings & Health
- ✅ `GET /api/v1/settings/config` - Get configuration
- ✅ `POST /api/v1/settings/test/{service}` - Test service
- ✅ `GET /health` - Health check
- ✅ `GET /ready` - Readiness check

## WebSocket

- ✅ `ws://localhost:8000/ws` - Real-time updates
  - Events: `incident_created`, `incident_updated`, `audit_created`

## Button Functionality Checklist

### SOC Dashboard
- ✅ View incidents list
- ✅ Filter by severity/status
- ✅ Search incidents
- ✅ Click incident to view details
- ✅ WebSocket real-time updates

### Incident Detail Panel
- ✅ Dispatch Responder button → Calls `/api/v1/incidents/{id}/actions/dispatch`
- ✅ Request Evidence button → Calls `/api/v1/incidents/{id}/actions/request-evidence`
- ✅ Freeze Donation Flow button → Calls `/api/v1/incidents/{id}/actions/freeze`
- ✅ Status update dropdown → Calls `PATCH /api/v1/incidents/{id}/status`

### Decision Bundles
- ✅ Create decision bundle
- ✅ View consensus status
- ✅ Dispatch via bundle
- ✅ Freeze via bundle
- ✅ Request evidence via bundle

### Triage Page
- ✅ Submit triage request → Calls `POST /api/v1/triage/request`
- ✅ View triage results
- ✅ View created incident

### Audit Page
- ✅ View audit records → Calls `GET /api/v1/audit/records`
- ✅ Filter by action type
- ✅ View audit details

### Settings Page
- ✅ View configuration → Calls `GET /api/v1/settings/config`
- ✅ Test services → Calls `POST /api/v1/settings/test/{service}`
- ✅ View health status

## Troubleshooting

### API not starting
1. Check if port 8000 is available: `netstat -an | findstr :8000`
2. Check Python dependencies: `cd packages/api && pip install -r requirements.txt`
3. Check for errors in API logs

### Dashboard not starting
1. Check if port 5173 is available: `netstat -an | findstr :5173`
2. Install npm dependencies: `npm install`
3. Check for errors in dashboard logs

### Buttons not working
1. Check browser console for errors
2. Verify API is running: `curl http://127.0.0.1:8000/health`
3. Check CORS settings in `packages/api/main.py`
4. Verify vite proxy is configured in `packages/dashboard/vite.config.ts`

### WebSocket not connecting
1. Check WebSocket endpoint: `ws://localhost:8000/ws`
2. Verify WebSocket manager is initialized
3. Check browser console for connection errors

## Production Mode

To run in production mode (no mocks, fail fast on missing keys):

```bash
# Set environment variable
set MODE=PROD_REALTIME

# Or in .env file
MODE=PROD_REALTIME
```

This will:
- Require all API keys to be present
- Disable all mock services
- Fail fast if dependencies are missing
- Enforce strict timeouts

## Testing

Run E2E tests:
```bash
cd packages/api
pytest tests/test_e2e.py -v
```

Run verification script:
```bash
cd packages/api
python verify_stability.py
```
