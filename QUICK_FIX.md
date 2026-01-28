# Quick Fix Guide

## ✅ Fixed Issues

### 1. "Could not import module 'main'"
**Problem**: Running uvicorn from wrong directory

**Solution**: Use one of these methods:

**Option A - Use npm script** (Easiest):
```powershell
npm run dev:api
```

**Option B - Use start script**:
```powershell
.\start_api.ps1
```

**Option C - Manual**:
```powershell
cd packages\api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. "ModuleNotFoundError: No module named 'pytest_xprocess'"
**Problem**: Missing dependency for anchorpy pytest plugin

**Solution**: Already fixed! Added to requirements.txt. Install with:
```powershell
pip install pytest-xprocess
```

Or run tests without anchorpy plugin:
```powershell
cd packages\api
python -m pytest tests/test_smoke.py -v -p no:anchorpy
```

### 3. Duplicate pytest.ini entries
**Problem**: pytest.ini had duplicate config entries

**Solution**: Fixed! Rewrote pytest.ini with clean config.

## 🚀 Quick Start Commands

### Start API Server
```powershell
# Easiest way:
npm run dev:api

# Or use script:
.\start_api.ps1
```

### Run Tests
```powershell
cd packages\api
python -m pytest tests/test_smoke.py -v -p no:anchorpy
```

### Verify Server
```powershell
curl http://localhost:8000/health
```

## 📝 Notes

- Always run uvicorn from `packages/api` directory
- Tests can be run with `-p no:anchorpy` to avoid xprocess dependency
- Server should start instantly and show startup banner with mode info
