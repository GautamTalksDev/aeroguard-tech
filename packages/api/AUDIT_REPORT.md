# FastAPI Backend Reliability Audit Report

**Date**: 2024-12-19  
**Scope**: Complete audit of FastAPI backend for reliability issues, startup blocking, and production readiness

---

## Executive Summary

This audit identifies **critical reliability issues** that can cause endpoints to hang indefinitely, startup blocking problems, and missing production-grade infrastructure. The backend requires significant refactoring to meet production standards.

### Critical Issues Found

1. **GET /api/v1/incidents/ can hang** - Multiple potential blocking points
2. **OPTIONS preflight can hang** - CORS middleware issues
3. **Startup blocking** - Service initialization happens synchronously
4. **No unified config system** - Scattered env var reads
5. **No repository layer** - Direct MongoDB access in routers
6. **No timeout/retry policy** - Inconsistent error handling
7. **No observability** - Print statements instead of structured logging
8. **WebSocket instability** - Can crash backend on errors

---

## 1. Endpoint Hanging Analysis

### 1.1 GET /api/v1/incidents/ Hanging Points

**File**: `packages/api/routers/incidents.py:119-235`

**Issues Identified**:

1. **Lazy Service Initialization** (Line 44-50)
   - `get_mongodb_service()` creates new `MongoDBService()` on first call
   - Service constructor may attempt connection if `use_mock=False`
   - **Risk**: If MongoDB URI is invalid, constructor may hang

2. **Database Query Without Timeout** (Line 198-203)
   ```python
   cursor = collection.find(query).sort(db_sort_key, sort_direction).limit(limit)
   result_incidents = await asyncio.wait_for(
       cursor.to_list(length=limit),
       timeout=5.0
   )
   ```
   - **Issue**: `asyncio.wait_for` timeout exists BUT:
     - If `service.db` is None, falls through to mock mode (good)
     - BUT if `service.db` exists but connection is stale, query may hang before timeout
   - **Risk**: Network partition or MongoDB slow response

3. **Mock Data Access Without Lock** (Line 174-195)
   - Direct access to `service._mock_data["incidents"]`
   - No thread safety for concurrent requests
   - **Risk**: Race conditions in multi-request scenarios

4. **Embedding Service Call** (Line 214-215)
   - Removes embedding from response (safe)
   - But if called during incident creation, embedding generation may hang

**Root Cause**: Mixed mock/real mode detection logic. Service state unclear.

**Priority**: **CRITICAL** - This endpoint is called frequently by frontend

---

### 1.2 OPTIONS Preflight Hanging

**File**: `packages/api/middleware/cors_options.py:16-29`

**Current Implementation**:
```python
if request.method == "OPTIONS":
    response = StarletteResponse(status_code=200, headers={...})
    return response
```

**Issues**:

1. **Config Access** (Line 23)
   - Accesses `config.CORS_ORIGINS` during request
   - Config loaded at module import (safe)
   - BUT: If config module has blocking imports, OPTIONS may hang

2. **No Timeout Protection** (Line 33-37)
   - `call_next(request)` wrapped in `asyncio.wait_for(timeout=30.0)`
   - BUT: OPTIONS requests bypass this (return immediately)
   - **Risk**: If OPTIONS handler has bug, could still hang

**Root Cause**: OPTIONS handler is correct, but underlying CORS middleware may have issues.

**Priority**: **MEDIUM** - OPTIONS should be instant, current implementation looks safe

---

## 2. Startup Hooks & Dependency Initialization

### 2.1 Module-Level Initialization

**File**: `packages/api/main.py:50-74`

**Blocking Operations**:

1. **Service Instantiation** (Lines 63-68)
   ```python
   gemini_service = GeminiService()
   mongodb_service = MongoDBService()
   solana_service = SolanaService()
   explainability_service = ExplainabilityService()
   change_stream_service = ChangeStreamService(mongodb_service)
   embedding_service = EmbeddingService()
   ```
   - **Issue**: All services created at module import time
   - **Risk**: If any constructor blocks (e.g., network call), Uvicorn won't start
   - **Current**: Services use lazy initialization internally, but instances created eagerly

2. **Config Validation** (Lines 14-48)
   ```python
   config.validate_and_raise(strict=strict_mode)
   ```
   - **Issue**: Blocks startup if validation fails
   - **Current**: Exits with `sys.exit(1)` - prevents server start
   - **Risk**: In production, config errors should be logged, not fatal

3. **Router Imports** (Line 56)
   ```python
   from routers import decisions, signals, whatif, ...
   ```
   - **Issue**: All routers imported at module level
   - **Risk**: If any router has blocking import, startup fails
   - **Current**: Routers use lazy service initialization (safe)

### 2.2 Lifespan Startup

**File**: `packages/api/main.py:77-113`

**Current Flow**:
1. Background task created for MongoDB connection (non-blocking) ✅
2. Server yields immediately ✅
3. Background task runs async

**Issues**:

1. **Background Task Not Awaited** (Line 110)
   ```python
   asyncio.create_task(background_connect())
   ```
   - **Issue**: Task created but not tracked
   - **Risk**: If task fails silently, no visibility
   - **Fix Needed**: Store task reference, log completion

2. **Change Stream Startup** (Line 95-99)
   ```python
   await change_stream_service.start_watching()
   ```
   - **Issue**: No timeout on `start_watching()`
   - **Risk**: If MongoDB change streams fail to initialize, hangs
   - **Current**: Wrapped in try/except (good)

3. **Auto-Seed** (Line 102)
   ```python
   await _auto_seed_incidents_if_needed()
   ```
   - **Issue**: Function not shown, may block
   - **Risk**: If seed logic is slow, delays mock data availability

**Priority**: **HIGH** - Startup should be instant, background tasks should be monitored

---

## 3. Request Path Tracing

### 3.1 GET /api/v1/incidents/ Request Flow

```
1. Request arrives → FastAPI router
2. CORSOptionsMiddleware → checks OPTIONS (if OPTIONS, return immediately)
3. CORSMiddleware → adds CORS headers
4. RequestIdMiddleware → assigns request_id
5. incidents.router → list_incidents()
6. get_mongodb_service() → creates MongoDBService if None
7. MongoDBService.__init__() → reads env vars, sets use_mock
8. list_incidents() → checks service.use_mock or service.db is None
9. If mock: reads service._mock_data["incidents"]
10. If real: queries MongoDB with 5s timeout
11. Returns response
```

**Blocking Points**:
- Step 6: Service creation (if constructor blocks)
- Step 9: Mock data access (no lock)
- Step 10: MongoDB query (5s timeout, but may hang before timeout)

### 3.2 WebSocket /ws Request Flow

```
1. WebSocket handshake → FastAPI
2. websocket_endpoint() → manager.connect()
3. manager.connect() → websocket.accept()
4. Send welcome message
5. Check change_stream_service
6. If None: periodic ping loop
7. If exists: start_watching() with 5s timeout
8. Create watch tasks for incidents/audit
9. Handle messages loop
```

**Blocking Points**:
- Step 5: change_stream_service access (global variable)
- Step 7: start_watching() timeout (5s, but may hang)
- Step 8: watch_incidents() async generator (no timeout on iteration)

**Priority**: **CRITICAL** - WebSocket errors can crash backend

---

## 4. Prioritized Fix List

### Priority 1: CRITICAL - Endpoint Hanging

1. **Fix GET /api/v1/incidents/ hanging**
   - **File**: `packages/api/routers/incidents.py`
   - **Issue**: Service initialization and query timeouts
   - **Fix**: 
     - Pre-initialize services in lifespan
     - Add timeout to all MongoDB queries
     - Add lock for mock data access
   - **Impact**: Frontend cannot load incidents

2. **Fix WebSocket hanging**
   - **File**: `packages/api/routers/websocket.py`
   - **Issue**: Change stream iteration without timeout
   - **Fix**:
     - Add timeout to async generator iteration
     - Wrap watch tasks in timeout
     - Disconnect slow clients
   - **Impact**: WebSocket connections can hang indefinitely

### Priority 2: HIGH - Startup Blocking

3. **Fix service initialization blocking**
   - **File**: `packages/api/main.py`
   - **Issue**: Services created at module level
   - **Fix**:
     - Move service creation to lifespan startup
     - Make all constructors non-blocking
     - Add health checks after initialization
   - **Impact**: Server may not start if services fail

4. **Fix config validation blocking**
   - **File**: `packages/api/main.py:14-48`
   - **Issue**: `sys.exit(1)` on config error
   - **Fix**:
     - Log errors instead of exiting
     - Start server in degraded mode
     - Return errors in /ready endpoint
   - **Impact**: Server won't start with config errors

### Priority 3: MEDIUM - Architecture

5. **Create repository layer**
   - **Files**: New `packages/api/core/repositories/`
   - **Issue**: Direct MongoDB access in routers
   - **Fix**:
     - Create `IncidentRepository` interface
     - Implement `MongoIncidentRepository` and `InMemoryIncidentRepository`
     - Update routers to use repository
   - **Impact**: Better testability, consistent data access

6. **Add unified config system**
   - **File**: New `packages/api/core/config.py`
   - **Issue**: Scattered `os.getenv()` calls
   - **Fix**:
     - Use Pydantic BaseSettings
     - Support DEV/DEMO/PROD modes
     - Validate only in PROD mode
   - **Impact**: Centralized configuration, better validation

7. **Add timeout/retry policy**
   - **File**: New `packages/api/core/http.py`
   - **Issue**: Inconsistent timeout handling
   - **Fix**:
     - Create async request helper with timeout
     - Add retry for idempotent operations
     - Apply to all external calls
   - **Impact**: No endpoint can hang longer than timeout

### Priority 4: LOW - Observability

8. **Add structured logging**
   - **File**: New `packages/api/core/logging.py`
   - **Issue**: Print statements everywhere
   - **Fix**:
     - Replace prints with structured JSON logs
     - Add request_id to all logs
     - Add log levels
   - **Impact**: Better debugging, production monitoring

9. **Add metrics endpoint**
   - **File**: New `packages/api/routers/metrics.py`
   - **Issue**: No metrics collection
   - **Fix**:
     - Track request count, errors, latency
     - Expose /metrics endpoint
     - Track WebSocket connections
   - **Impact**: Production monitoring

---

## 5. Files Requiring Changes

### Critical Fixes (Must Do)
1. `packages/api/routers/incidents.py` - Fix hanging endpoint
2. `packages/api/routers/websocket.py` - Fix WebSocket hanging
3. `packages/api/main.py` - Fix startup blocking
4. `packages/api/services/mongodb_service.py` - Add timeouts

### Architecture Refactoring (Should Do)
5. `packages/api/core/config.py` - New unified config
6. `packages/api/core/repositories/incident_repository.py` - New repository
7. `packages/api/core/repositories/decision_repository.py` - New repository
8. `packages/api/core/http.py` - New timeout/retry helper
9. `packages/api/core/logging.py` - New structured logging
10. `packages/api/routers/metrics.py` - New metrics endpoint

### Infrastructure (Nice to Have)
11. `packages/api/middleware/rate_limit.py` - Rate limiting
12. `packages/api/middleware/auth.py` - API key guard
13. `packages/api/tests/test_smoke.py` - Smoke tests

---

## 6. Recommended Implementation Order

### Phase 1: Critical Fixes (Week 1)
1. Fix GET /api/v1/incidents/ hanging
2. Fix WebSocket hanging
3. Fix startup blocking
4. Add health/ready endpoints with timeouts

### Phase 2: Architecture (Week 2)
5. Create unified config system
6. Create repository layer
7. Add timeout/retry policy
8. Refactor routers to use repositories

### Phase 3: Observability (Week 3)
9. Add structured logging
10. Add metrics endpoint
11. Add request ID middleware (already exists)
12. Add exception handler

### Phase 4: Production Hardening (Week 4)
13. Add rate limiting
14. Add API key guard
15. Add smoke tests
16. Add E2E tests

---

## 7. Testing Strategy

### Smoke Tests Required
- `/health` returns < 200ms
- `/ready` returns < 1s (even if deps down)
- `/api/v1/incidents/` returns < 500ms in DEMO mode
- `/ws` connects successfully in DEMO mode
- OPTIONS preflight returns correctly

### Integration Tests Required
- Create incident → list includes it
- WebSocket receives incident_created event within 1s
- Triage runs → audit entry created → WebSocket receives update

---

## 8. Risk Assessment

### High Risk
- **Endpoint hanging**: Frontend becomes unusable
- **WebSocket hanging**: Real-time updates fail
- **Startup blocking**: Server won't start

### Medium Risk
- **No repository layer**: Hard to test, inconsistent data access
- **No unified config**: Hard to manage, validation issues
- **No observability**: Hard to debug production issues

### Low Risk
- **No metrics**: Can't monitor performance
- **No rate limiting**: Vulnerable to abuse
- **No API key guard**: Security risk in production

---

## Conclusion

The FastAPI backend has **critical reliability issues** that must be addressed before production deployment. The most urgent fixes are:

1. **GET /api/v1/incidents/ hanging** - Blocks frontend
2. **WebSocket hanging** - Blocks real-time updates
3. **Startup blocking** - Prevents server start

After critical fixes, architectural improvements (repository layer, unified config) will improve maintainability and testability.

**Estimated Effort**: 4 weeks for complete refactoring
**Critical Fixes**: 1 week
**Architecture**: 1 week
**Observability**: 1 week
**Production Hardening**: 1 week

---

**Next Steps**: 
1. Review this audit with team
2. Prioritize fixes based on business needs
3. Create implementation tickets
4. Begin Phase 1 critical fixes
