# AeroGuard Testing Guide

## Overview

This document provides comprehensive instructions for running end-to-end tests for the AeroGuard system.

## Prerequisites

### Required Services
1. **MongoDB** - Running and accessible (or mock mode enabled)
2. **API Server** - Running on `http://127.0.0.1:8000`
3. **Python Environment** - Python 3.9+ with virtual environment

### Optional Services
- **ElevenLabs API Key** - For audio generation tests (falls back to mock)
- **Solana RPC** - For blockchain tests (falls back to mock)
- **Gemini API Key** - For AI tests (falls back to mock)

## Installation

### 1. Install Test Dependencies

```bash
cd packages/api
pip install -r requirements-test.txt
```

This installs:
- `pytest` - Test framework
- `pytest-asyncio` - Async test support
- `httpx` - HTTP client for API tests
- `websockets` - WebSocket client for real-time tests

### 2. Verify API Server is Running

```bash
# Check if API is running
curl http://127.0.0.1:8000/health

# Expected output:
# {"status":"alive"}
```

If the API is not running, start it:

```bash
cd packages/api
.\.venv\Scripts\Activate.ps1  # Windows
# or
source .venv/bin/activate      # Linux/Mac

uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

## Running Tests

### Run All Tests

```bash
cd packages/api
pytest tests/test_e2e.py -v
```

### Run Specific Test

```bash
pytest tests/test_e2e.py::test_health_endpoint_performance -v
```

### Run with Detailed Output

```bash
pytest tests/test_e2e.py -v -s
```

The `-s` flag shows print statements and detailed output.

## Test Suite

### 1. Health Endpoint Performance Test
**Test**: `test_health_endpoint_performance`

**What it does**: Verifies `/health` endpoint responds in < 200ms

**Expected output**:
```
✓ Health endpoint responded in 45.23ms
PASSED
```

**Failure messages**:
- `Health endpoint should return 200` - API server not running
- `Health endpoint took 350ms (should be < 200ms)` - Performance issue

**How to fix**:
- Ensure API server is running
- Check system resources (CPU/memory)
- Restart API server

---

### 2. Ready Endpoint Dependency Status Test
**Test**: `test_ready_endpoint_dependency_status`

**What it does**: Checks `/ready` returns status of all dependencies

**Expected output**:
```
✓ Ready endpoint returned status: ready
  MongoDB: True
  LLM: True
  WebSocket connections: 0
PASSED
```

**Failure messages**:
- `Ready endpoint should return 200` - API server not running
- `Should report MongoDB status` - Missing MongoDB configuration

**How to fix**:
- Check `.env` file has `MONGODB_URI` set
- Verify MongoDB is running: `mongosh <your-connection-string>`
- Check API logs for connection errors

---

### 3. Create and Retrieve Incident Test
**Test**: `test_create_and_retrieve_incident`

**What it does**: Creates incident via POST, verifies it appears in GET list

**Expected output**:
```
✓ Created incident: inc_1234567890
✓ Retrieved incident from list
PASSED
```

**Failure messages**:
- `Failed to create incident` - Database connection issue
- `Created incident not found in incidents list` - Database consistency issue

**How to fix**:
- Verify MongoDB is connected
- Check incident creation endpoint: `POST /api/v1/incidents`
- Increase delay in test if using slow database

---

### 4. WebSocket Real-Time Events Test
**Test**: `test_websocket_real_time_events`

**What it does**: Connects to WebSocket, creates incident, verifies event received within 1s

**Expected output**:
```
✓ WebSocket connected
✓ Created incident: inc_1234567890
✓ WebSocket event received in 234.56ms
PASSED
```

**Failure messages**:
- `WebSocket connection failed` - WebSocket server not running
- `WebSocket did not receive event within 2 seconds` - Change stream not working
- `Event took 1500ms (should be < 1000ms)` - Performance issue

**How to fix**:
- Verify WebSocket endpoint is accessible: `ws://127.0.0.1:8000/ws`
- Check MongoDB Change Streams are enabled (requires replica set)
- If using mock mode, verify polling is working
- Check API logs for WebSocket errors

---

### 5. Triage Endpoint and Audit Test
**Test**: `test_triage_endpoint_and_audit`

**What it does**: Runs triage analysis, verifies incident created and audit logged

**Expected output**:
```
✓ Triage completed, created incident: inc_1234567890
✓ Audit entry created for triage run
PASSED
```

**Failure messages**:
- `Triage failed` - Gemini API or triage service error
- `Should have audit entry for triage run` - Audit service not logging

**How to fix**:
- Check `.env` has `GEMINI_API_KEY` or `USE_MOCK_GEMINI=true`
- Verify audit service is initialized
- Check API logs for triage errors

---

### 6. ElevenLabs Audio Endpoint Test
**Test**: `test_elevenlabs_audio_endpoint`

**What it does**: Generates audio alert for incident

**Expected output**:
```
✓ Created test incident: inc_1234567890
✓ Audio generated successfully (latency: 1234ms)
PASSED
```

**Failure messages**:
- `Audio generation failed` - ElevenLabs API error
- `Should include audio data` - Response format error

**How to fix**:
- Set `ELEVENLABS_API_KEY` in `.env` or use mock mode
- Check ElevenLabs API quota/limits
- Verify audio endpoint: `POST /api/v1/audio/generate/{incident_id}`

---

### 7. Solana Endpoint Test
**Test**: `test_solana_endpoint`

**What it does**: Verifies Solana RPC connection

**Expected output**:
```
✓ Solana endpoint: pass - Solana RPC connection successful
PASSED
```

**Failure messages**:
- `Solana test failed` - RPC connection error

**How to fix**:
- Set `SOLANA_RPC_URL` in `.env` (e.g., `https://api.devnet.solana.com`)
- Or use mock mode: `USE_MOCK_SOLANA=true`
- Verify RPC endpoint is accessible

---

## Common Issues

### Issue: `ModuleNotFoundError: No module named 'pytest'`
**Solution**: Install test dependencies
```bash
pip install -r requirements-test.txt
```

### Issue: `Connection refused` errors
**Solution**: Ensure API server is running
```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

### Issue: `MongoDB connection timeout`
**Solution**: 
- Check MongoDB is running
- Verify connection string in `.env`
- Or enable mock mode: `USE_MOCK_MONGODB=true`

### Issue: `WebSocket connection failed`
**Solution**:
- Verify API server supports WebSocket
- Check firewall/proxy settings
- Ensure no other service is using port 8000

### Issue: Tests are slow (> 30s total)
**Solution**:
- Use mock mode for external services
- Check network latency
- Reduce test timeouts if appropriate

## Continuous Integration

To run tests in CI/CD:

```bash
# Install dependencies
pip install -r requirements.txt
pip install -r requirements-test.txt

# Set environment variables for mock mode
export USE_MOCK_GEMINI=true
export USE_MOCK_ELEVENLABS=true
export USE_MOCK_SOLANA=true
export USE_MOCK_MONGODB=true

# Start API server in background
uvicorn main:app --host 127.0.0.1 --port 8000 &
sleep 5  # Wait for server to start

# Run tests
pytest tests/test_e2e.py -v

# Stop API server
kill %1
```

## Expected Test Duration

- **All tests**: ~15-30 seconds (with real services)
- **All tests**: ~5-10 seconds (with mock mode)
- **Individual test**: 1-5 seconds

## Success Criteria

All tests should pass with:
- ✓ Green checkmarks for each test
- No errors or warnings
- Total duration < 30 seconds

Example successful output:
```
tests/test_e2e.py::test_health_endpoint_performance PASSED
tests/test_e2e.py::test_ready_endpoint_dependency_status PASSED
tests/test_e2e.py::test_create_and_retrieve_incident PASSED
tests/test_e2e.py::test_websocket_real_time_events PASSED
tests/test_e2e.py::test_triage_endpoint_and_audit PASSED
tests/test_e2e.py::test_elevenlabs_audio_endpoint PASSED
tests/test_e2e.py::test_solana_endpoint PASSED

======================== 7 passed in 12.34s ========================
```
