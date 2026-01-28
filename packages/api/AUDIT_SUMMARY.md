# FastAPI Backend Audit & Refactoring Summary

## Quick Reference

### Audit Report
📄 **File**: `packages/api/AUDIT_REPORT.md`
- Complete analysis of reliability issues
- Identifies why endpoints hang
- Lists all startup hooks and blocking calls
- Traces request paths for `/api/v1/incidents/` and `/ws`
- Prioritized fix list with file names

### Refactoring Plan
📄 **File**: `packages/api/REFACTORING_PLAN.md`
- Complete implementation plan for all requirements
- Code examples for each component
- File structure and diffs
- Implementation checklist
- 4-week timeline

---

## Critical Issues Found

### 1. GET /api/v1/incidents/ Can Hang
**Root Cause**: 
- Lazy service initialization may block
- MongoDB queries may hang before timeout
- Mock data access not thread-safe

**Fix Priority**: **CRITICAL**
**Files**: `packages/api/routers/incidents.py`

### 2. WebSocket Can Hang
**Root Cause**:
- Change stream iteration without timeout
- Watch tasks can block indefinitely
- No client timeout/disconnect handling

**Fix Priority**: **CRITICAL**
**Files**: `packages/api/routers/websocket.py`

### 3. Startup Blocking
**Root Cause**:
- Services created at module level
- Config validation exits on error
- Background tasks not monitored

**Fix Priority**: **HIGH**
**Files**: `packages/api/main.py`

---

## Implementation Phases

### Phase 1: Critical Fixes (Week 1) ⚠️
**Goal**: Fix hanging endpoints and startup blocking

1. Create unified config system (`core/config.py`)
2. Fix GET /api/v1/incidents/ hanging
3. Fix WebSocket hanging
4. Add health/ready endpoints
5. Fix startup blocking

**Deliverable**: All endpoints respond within timeout, server starts instantly

### Phase 2: Architecture (Week 2) 🏗️
**Goal**: Clean architecture with repository layer

1. Create repository interfaces
2. Implement Mongo/InMemory repositories
3. Update routers to use repositories
4. Add timeout/retry policy
5. Apply to all external calls

**Deliverable**: Clean separation of concerns, consistent data access

### Phase 3: Observability (Week 3) 📊
**Goal**: Production-grade logging and metrics

1. Add structured JSON logging
2. Update request ID middleware
3. Add exception handler
4. Add metrics collector
5. Add /metrics endpoint

**Deliverable**: Full observability, easy debugging

### Phase 4: Production Hardening (Week 4) 🔒
**Goal**: Security and reliability

1. Add API key middleware
2. Add rate limiting
3. Add smoke tests
4. Add E2E tests
5. Update WebSocket stability
6. Add frontend status display

**Deliverable**: Production-ready backend

---

## Key Files to Create/Update

### New Core Modules
- `packages/api/core/config.py` - Unified config with Pydantic
- `packages/api/core/repositories/` - Repository layer
- `packages/api/core/http.py` - Timeout/retry helpers
- `packages/api/core/logging.py` - Structured logging
- `packages/api/core/metrics.py` - Metrics collector

### New Routers
- `packages/api/routers/health.py` - Health/ready endpoints
- `packages/api/routers/metrics.py` - Metrics endpoint

### New Middleware
- `packages/api/middleware/auth.py` - API key guard
- `packages/api/middleware/rate_limit.py` - Rate limiting

### Tests
- `packages/api/tests/test_smoke.py` - Smoke tests

---

## Mode System

### Modes
- **MOCK**: All integrations mocked
- **HYBRID**: Real Mongo + WS, others mocked unless enabled
- **REAL**: All integrations real (requires all keys)

### Per-Integration Toggles
- `USE_REAL_MONGO`
- `USE_REAL_LLM`
- `USE_REAL_ELEVENLABS`
- `USE_REAL_SOLANA`
- `USE_REAL_SNOWFLAKE`

### Default: HYBRID mode
- Real MongoDB + WebSocket enabled
- Other integrations mocked unless explicitly enabled

---

## Testing Strategy

### Smoke Tests (Must Always Pass)
```bash
# Health endpoint < 200ms
curl --max-time 0.2 http://localhost:8000/health

# Ready endpoint < 1s
curl --max-time 1 http://localhost:8000/ready

# Incidents endpoint < 500ms (DEMO mode)
curl --max-time 0.5 http://localhost:8000/api/v1/incidents/

# OPTIONS preflight
curl -X OPTIONS http://localhost:8000/api/v1/incidents/ \
  -H "Origin: http://localhost:5173"
```

### Run Tests
```bash
# Smoke tests
python -m pytest packages/api/tests/test_smoke.py -v

# All tests
python -m pytest packages/api/tests/ -v
```

---

## Quick Start Implementation

### Step 1: Create Config System
```bash
# Create core directory
mkdir -p packages/api/core/repositories

# Create config.py (see REFACTORING_PLAN.md for full code)
touch packages/api/core/config.py
```

### Step 2: Update Main.py
- Move service initialization to lifespan
- Add background task monitoring
- Add startup banner

### Step 3: Create Repository Layer
- Define interfaces
- Implement Mongo/InMemory repositories
- Update incidents router

### Step 4: Add Observability
- Structured logging
- Metrics collection
- Exception handling

---

## Success Criteria

### Phase 1 Complete When:
- ✅ `/health` returns < 200ms
- ✅ `/ready` returns < 1s
- ✅ `/api/v1/incidents/` returns < 500ms in DEMO
- ✅ Server starts instantly (no blocking)
- ✅ WebSocket connects in DEMO mode

### Phase 2 Complete When:
- ✅ Repository layer implemented
- ✅ All routers use repositories
- ✅ Timeout/retry applied to all external calls
- ✅ No direct MongoDB access in routers

### Phase 3 Complete When:
- ✅ Structured JSON logs
- ✅ Request ID in all logs
- ✅ Metrics endpoint working
- ✅ Exception handler returns consistent JSON

### Phase 4 Complete When:
- ✅ API key guard in PROD mode
- ✅ Rate limiting on critical endpoints
- ✅ All smoke tests pass
- ✅ E2E tests pass
- ✅ Frontend shows system status

---

## Next Actions

1. **Review** `AUDIT_REPORT.md` for detailed analysis
2. **Review** `REFACTORING_PLAN.md` for implementation details
3. **Prioritize** phases based on business needs
4. **Create tickets** for Phase 1 tasks
5. **Begin implementation** starting with config system

---

## Questions?

- **Why endpoints hang?** → See `AUDIT_REPORT.md` Section 1
- **How to fix startup?** → See `REFACTORING_PLAN.md` Section 3
- **What's the architecture?** → See `REFACTORING_PLAN.md` Section 4
- **How to test?** → See `REFACTORING_PLAN.md` Section 9

---

**Status**: ✅ Audit Complete, 📋 Plan Ready, 🚀 Ready to Implement
