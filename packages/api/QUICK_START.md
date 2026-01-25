# Quick Start Guide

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

