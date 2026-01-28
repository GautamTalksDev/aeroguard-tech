# Fixed: Audit Logs and Settings Issues

## Issues Fixed

### 1. Audit Logs - "Failed to load audit logs"

**Problem**: 
- Audit endpoint was creating its own `MongoDBService` instance
- When `db` was `None`, it tried to access `mongodb_service.db["audit"]` which failed
- Mock data wasn't properly initialized

**Fix**:
- Updated `packages/api/routers/audit.py` to use shared `get_mongodb_service()` instance
- Added proper mock data initialization checks
- Added fallback to mock mode when DB access fails
- Improved error handling with logging

**Changes**:
```python
# Before: Created new instance
mongodb_service = MongoDBService()

# After: Uses shared instance
from routers.incidents import get_mongodb_service
mongodb_service = get_mongodb_service()
```

### 2. Settings Page - MongoDB Connection Failed

**Problem**:
- Settings router was creating separate service instances
- Health check wasn't handling mock mode properly

**Fix**:
- Updated `packages/api/routers/settings.py` to use shared service instances
- Improved health check error handling
- Better mock mode detection

### 3. Settings Page - Gemini Model Not Found

**Problem**:
- Default model was `gemini-pro` which is deprecated
- Error: "404 models/gemini-pro is not found for API version v1beta"

**Fix**:
- Updated default model to `gemini-1.5-flash` in `packages/api/core/config.py`
- Improved error messages in `packages/api/services/gemini_service.py`
- Added better handling for model not found errors

**Changes**:
```python
# Before
GEMINI_MODEL: str = Field(default="gemini-pro", env="GEMINI_MODEL")

# After
GEMINI_MODEL: str = Field(default="gemini-1.5-flash", env="GEMINI_MODEL")
```

## Files Modified

1. **packages/api/routers/audit.py**
   - Uses shared MongoDB service instance
   - Proper mock data initialization
   - Better error handling

2. **packages/api/routers/settings.py**
   - Uses shared service instances
   - Improved health checks
   - Better error messages

3. **packages/api/core/config.py**
   - Updated default Gemini model to `gemini-1.5-flash`

4. **packages/api/services/gemini_service.py**
   - Improved health check error handling
   - Better model not found error messages

## Testing

After restarting the backend server:

1. **Audit Page**:
   - Should load without errors
   - Shows "No audit records found" if empty (expected in mock mode)
   - No more 500 errors

2. **Settings Page**:
   - Should load configuration successfully
   - MongoDB shows "Mock Mode" (expected if not connected)
   - Gemini shows correct model name
   - Service tests work correctly

## Verification

```bash
# Test audit endpoint
curl http://localhost:8000/api/v1/audit/records?limit=10

# Test settings endpoint
curl http://localhost:8000/api/v1/settings/config
```

Both should return 200 OK with proper JSON responses.

## Notes

- In mock mode, audit logs will be empty until signals/incidents are created
- MongoDB connection failures gracefully fall back to mock mode
- Gemini model errors now provide helpful suggestions
- All endpoints use shared service instances for consistency
