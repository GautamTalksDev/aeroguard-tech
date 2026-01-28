# Quick Start Guide

<<<<<<< HEAD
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
=======
## Start the Backend Server

The backend needs to be running for the frontend to work. Here's how to start it:

### Option 1: Using npm (Recommended)
```powershell
npm run dev:api
```

### Option 2: Using Python directly
```powershell
cd packages/api
python -m uvicorn main:app --reload --port 8000
```

## Start Both Frontend and Backend

```powershell
npm run dev
```

This starts both:
- Backend API: http://localhost:8000
- Frontend Dashboard: http://localhost:5173

## Verify Backend is Running

1. Open http://localhost:8000/health in your browser
2. You should see: `{"name":"AeroGuard API","status":"operational",...}`

## Common Issues

### Backend won't start
- Check if port 8000 is already in use
- Make sure Python dependencies are installed: `pip install -r requirements.txt`

### WebSocket connection fails
- Make sure backend is running on port 8000
- Check browser console for connection errors

### API timeouts
- Backend should respond within 10 seconds
- If MongoDB is slow, it will fall back to mock mode automatically

## Test Endpoints

Run the test script:
```powershell
cd packages/api
python test_endpoints.py
```

This will test:
- Health endpoint
- Root endpoint  
- Incidents endpoint
- WebSocket endpoint (info only)

>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
