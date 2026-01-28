# Quick Start Guide

## Starting the API Server

**Important**: You must run uvicorn from the `packages/api` directory!

```powershell
# Navigate to API directory
cd packages/api

# Start the server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Or from the root directory:
```powershell
python -m uvicorn packages.api.main:app --host 0.0.0.0 --port 8000 --reload
```

## Running Tests

```powershell
# Navigate to API directory
cd packages/api

# Run smoke tests
python -m pytest tests/test_smoke.py -v

# Run all tests
python -m pytest tests/ -v
```

## Verifying Endpoints

Once the server is running, test these endpoints:

```powershell
# Health check (should return < 200ms)
curl http://localhost:8000/health

# Readiness check (should return < 1s)
curl http://localhost:8000/ready

# Incidents list (should return < 500ms in DEMO mode)
curl http://localhost:8000/api/v1/incidents/

# Metrics
curl http://localhost:8000/metrics
```

## Troubleshooting

### Error: "Could not import module 'main'"
**Solution**: Make sure you're in the `packages/api` directory when running uvicorn.

### Error: "ModuleNotFoundError: No module named 'pytest_xprocess'"
**Solution**: Install the missing dependency:
```powershell
pip install pytest-xprocess
```

### Error: "python-dotenv could not parse statement"
**Solution**: This is a warning, not an error. The server will still start. Check your `.env` file for syntax issues.
