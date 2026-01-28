# Fixed: "API returned no incidents" Issue

## Problem
The seed endpoint was creating incidents, but the list endpoint wasn't finding them because they were using different storage instances.

## Root Cause
- **Seed endpoint** used `mongodb_service.insert_incident()` → stored in `mongodb_service._mock_data["incidents"]`
- **List endpoint** used repository pattern → read from `InMemoryIncidentRepository._incidents` (separate storage)
- They weren't sharing the same data!

## Solution

### 1. Unified Storage
- Updated `InMemoryIncidentRepository` to use `mongodb_service._mock_data["incidents"]` when available
- Repository now shares the same storage as `mongodb_service.insert_incident()`

### 2. Repository Pattern in Seed
- Updated seed endpoint to use repository pattern (`repo.create()`) instead of `mongodb_service.insert_incident()`
- Ensures consistency with list endpoint

### 3. Shared Service Instance
- Seed endpoint now uses `get_mongodb_service()` from incidents router
- Ensures both endpoints use the same `mongodb_service` instance

## Changes Made

**File**: `packages/api/core/repositories/in_memory_incident_repository.py`
- Added `mongodb_service` parameter to constructor
- Added `_get_incidents_list()` and `_set_incidents_list()` methods
- Repository now reads/writes to `mongodb_service._mock_data["incidents"]`

**File**: `packages/api/core/repositories/factory.py`
- Updated to pass `mongodb_service` to `InMemoryIncidentRepository`

**File**: `packages/api/routers/seed.py`
- Changed to use `get_mongodb_service()` from incidents router
- Updated to use repository pattern (`repo.create()`) instead of direct `insert_incident()`

## Testing

After restarting the server:
1. Click "Seed Incidents" button
2. Incidents should appear immediately
3. No more "API returned no incidents" message

## Verification

```bash
# Test seed endpoint
curl -X POST http://localhost:8000/api/v1/seed/incidents

# Test list endpoint
curl http://localhost:8000/api/v1/incidents/?limit=10
```

Both should return the same incidents!
