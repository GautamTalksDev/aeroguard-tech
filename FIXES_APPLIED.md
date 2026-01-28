# Fixed Issues

## Issue 1: "Could not import module 'main'"
**Problem**: Running uvicorn from root directory instead of `packages/api/`

**Solutions**:
1. **Use npm script** (recommended):
   ```powershell
   npm run dev:api
   ```

2. **Navigate to API directory first**:
   ```powershell
   cd packages/api
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Use the start script**:
   ```powershell
   .\start_api.ps1
   ```

## Issue 2: "ModuleNotFoundError: No module named 'pytest_xprocess'"
**Problem**: `anchorpy` pytest plugin requires `pytest-xprocess` which wasn't installed

**Fixed**: Added `pytest-xprocess>=0.23.0` to `requirements.txt`

**To install**:
```powershell
cd packages/api
pip install pytest-xprocess
```

**Alternative**: Disable anchorpy plugin when running tests:
```powershell
python -m pytest tests/test_smoke.py -v -p no:anchorpy
```

## Quick Commands

### Start API Server
```powershell
# Option 1: Use npm script
npm run dev:api

# Option 2: Use start script
.\start_api.ps1

# Option 3: Manual
cd packages/api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Run Tests
```powershell
cd packages/api
python -m pytest tests/test_smoke.py -v -p no:anchorpy
```

### Verify Server is Running
```powershell
curl http://localhost:8000/health
```
