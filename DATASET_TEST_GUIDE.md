# End-to-End Test Guide for SOC Challenge Datasets

## Overview

This guide explains how to test the AeroGuard system using the provided SOC challenge datasets:
1. `SOC_challenge_datasheet_1.csv` (344 events)
2. `SOC_challenge_datasheet_2.csv` (558 events)
3. `D3_Security_ConUHacks_SOC_Triage_Challenge.pdf` (reference document)

## Prerequisites

1. **Backend API running** on `http://localhost:8000`
2. **Frontend Dashboard running** on `http://localhost:5173`
3. **Python dependencies installed** in `packages/api/`

## Quick Start

### 1. Start the Backend API

```powershell
cd packages/api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Start the Frontend Dashboard

```powershell
cd packages/dashboard
npm run dev
```

### 3. Run the End-to-End Test

```powershell
cd packages/api
python test_datasets_e2e.py
```

## What the Test Does

The test script (`test_datasets_e2e.py`) performs the following:

### Phase 1: API Health Checks
- Tests `/health` endpoint
- Tests `/ready` endpoint
- Tests `/incidents` endpoint
- Tests `/audit/records` endpoint
- Tests `/settings/config` endpoint
- Tests `/metrics` endpoint

### Phase 2: Dataset Loading
- Loads `SOC_challenge_datasheet_1.csv` (344 events)
- Loads `SOC_challenge_datasheet_2.csv` (558 events)
- Converts CSV events to signal format
- Validates signal schema compliance

### Phase 3: Signal Ingestion
- Ingests signals in batches of 50
- Uses `/api/v1/triage/signal/ingest` endpoint
- Handles validation errors gracefully
- Reports ingestion statistics

### Phase 4: Triage Processing
- Groups signals by 30-minute time windows
- Triggers triage analysis on groups with 3+ signals
- Uses `/api/v1/triage/triage/request` endpoint
- Creates incidents from triage results

### Phase 5: Incident Testing
- Fetches created incidents
- Tests incident action endpoints:
  - Request Evidence
  - Dispatch Responder

## Signal Conversion

The test converts CSV events to the SignalIngest schema:

**CSV Fields → Signal Fields:**
- `event_id` → `signal_id` (sanitized, max 100 chars)
- `event_type` → `signal_type` (mapped to enum: security, operational, financial, etc.)
- `timestamp_utc` → `timestamp` (ISO 8601 format)
- `confidence` + `severity` → `value` (normalized -1.0 to 1.0)
- `source` → `source` (max 200 chars)
- All other fields → `metadata` object

**Severity Mapping:**
- Critical → value: 1.0
- High → value: 0.75
- Medium → value: 0.5
- Low → value: 0.25
- Informational → value: 0.1

## Expected Results

After running the test, you should see:

1. **Signals Ingested**: ~900 signals (344 + 558)
2. **Triage Runs**: Multiple triage analyses triggered
3. **Incidents Created**: New incidents from triage results
4. **Audit Logs**: Entries for all signal ingestions and triage runs

## Verification Steps

### 1. Check Dashboard
- Open `http://localhost:5173`
- Navigate to **SOC Dashboard**
- Verify incidents are displayed
- Check map shows incident locations

### 2. Check Incidents Page
- Navigate to **Incidents** page
- Verify list shows all incidents
- Test filtering and search

### 3. Check Triage Page
- Navigate to **Triage** page
- Verify pending incidents queue
- Test triage actions

### 4. Check Audit Page
- Navigate to **Audit** page
- Verify audit logs are displayed
- Check filtering works

### 5. Check Settings Page
- Navigate to **Settings** page
- Verify configuration loads
- Test service connectivity

## Troubleshooting

### API Not Running
```
[ERROR] API is not running
```
**Solution**: Start the API server first (see Quick Start)

### Signals Failing Validation (422)
```
[WARN] Failed to ingest signal: Client error '422 Unprocessable Content'
```
**Solution**: The signal conversion function has been fixed. If issues persist, check:
- Signal ID format (must match `^[a-zA-Z0-9_-]+$`)
- Signal type (must be enum value)
- Value range (-1.0 to 1.0)

### Datasets Not Found
```
[WARN] Dataset not found: SOC_challenge_datasheet_1.csv
```
**Solution**: Ensure CSV files are in the repository root directory

### Audit Endpoint 500 Error
The audit endpoint may return 500 if MongoDB is not connected. This is expected in mock mode.

## Manual Testing

You can also test manually using curl or Postman:

### Ingest a Signal
```bash
curl -X POST http://localhost:8000/api/v1/triage/signal/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "signal_id": "test_sig_001",
    "signal_type": "security",
    "timestamp": "2026-01-20T16:00:00Z",
    "value": 0.75,
    "source": "test_source",
    "metadata": {
      "confidence": 0.9
    }
  }'
```

### Trigger Triage
```bash
curl -X POST http://localhost:8000/api/v1/triage/triage/request \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "test_triage_001",
    "signals": ["test_sig_001", "test_sig_002"],
    "context": {
      "priority": "high"
    }
  }'
```

## Next Steps

After successful testing:
1. Review incidents in the dashboard
2. Test triage actions (Investigate, Escalate, Request Evidence)
3. Verify WebSocket real-time updates
4. Check audit trail for all actions
5. Test incident actions (Dispatch, Freeze)

## Files Modified

- `packages/api/test_datasets_e2e.py` - Main test script
- Signal conversion function updated to match schema
- Path resolution fixed for dataset files
- Unicode issues fixed for Windows console

## Notes

- The test runs in batches to avoid overwhelming the API
- Triage is triggered on time-windowed groups of signals
- All errors are logged but don't stop the test
- The test is designed to be idempotent (can run multiple times)
