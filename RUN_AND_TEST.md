# How to Run and Test AeroGuard.tech

## Prerequisites

1. **Python 3.10+** installed
2. **Node.js 18+** and npm installed
3. **Python dependencies** installed

## Quick Start (Both Services)

### Option 1: Run Everything Together (Recommended)
```bash
# Install all dependencies first (one-time setup)
npm run install:all

# Start both API and Dashboard together
npm run dev
```

This will start:
- **Backend API**: http://localhost:8000
- **Frontend Dashboard**: http://localhost:5173

### Option 2: Run Separately

**Terminal 1 - Backend API:**
```bash
cd packages/api
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend Dashboard:**
```bash
cd packages/dashboard
npm run dev
```

## Testing the Features

### 1. Test Health Endpoints

**Health Check (should return instantly):**
```bash
curl http://localhost:8000/health
```

**Ready Check (checks dependencies):**
```bash
curl http://localhost:8000/ready
```

**Metrics:**
```bash
curl http://localhost:8000/metrics
```

### 2. Test Incident Creation with Audio

**Create a new incident:**
```bash
curl -X POST http://localhost:8000/api/v1/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident with Audio",
    "description": "Testing audio generation",
    "severity": "critical",
    "type": "fire",
    "location": {
      "latitude": 45.4215,
      "longitude": -75.6972
    }
  }'
```

**Check if audio was generated:**
```bash
# Replace inc_xxxxx with the incident_id from the response above
curl http://localhost:8000/api/v1/audio/play/inc_xxxxx
```

### 3. Test Seed Endpoint (Creates Multiple Incidents)

```bash
curl -X POST http://localhost:8000/api/v1/seed/incidents
```

This will:
- Create multiple sample incidents
- Generate audio for each
- Broadcast via WebSocket
- Update the map in real-time

### 4. Test WebSocket Connection

**Using a WebSocket client (like `wscat`):**
```bash
# Install wscat if needed: npm install -g wscat
wscat -c ws://localhost:8000/ws
```

You should see connection messages and real-time updates when incidents are created.

**Or test via browser console:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('WebSocket message:', data);
  if (data.event_type === 'incident_created' && data.audio) {
    console.log('Audio URL:', data.audio.url);
  }
};
```

### 5. Test Frontend Features

1. **Open Dashboard**: http://localhost:5173
2. **Navigate to SOC Dashboard**: Click on "SOC Dashboard" in the navigation
3. **Test Real-time Updates**:
   - Open browser console (F12)
   - Click "Seed Incidents" button
   - Watch for:
     - New incidents appearing in the list
     - Audio playing automatically
     - Map markers updating
     - WebSocket messages in console

4. **Test Map Updates**:
   - Switch to "Map" tab
   - Click "Seed Incidents"
   - New markers should appear on the map immediately

5. **Test Audio Playback**:
   - When a new incident is created, audio should play automatically
   - Check browser console for audio playback logs
   - Audio files are cached at: `packages/api/audio_cache/`

### 6. Run Automated Tests

**Run smoke tests:**
```bash
cd packages/api
python -m pytest tests/test_smoke.py -v
```

**Run E2E tests:**
```bash
npm run test:e2e
```

## Verification Checklist

- [ ] Backend starts without errors
- [ ] Frontend loads at http://localhost:5173
- [ ] `/health` endpoint returns `{"ok": true}`
- [ ] `/ready` endpoint returns dependency status
- [ ] Creating an incident generates audio
- [ ] WebSocket connects and receives messages
- [ ] Frontend plays audio when incidents are created
- [ ] Map updates when new incidents arrive
- [ ] All buttons/actions work (Request Evidence, Dispatch Responder, etc.)

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (should be 3.10+)
- Install dependencies: `cd packages/api && pip install -r requirements.txt`
- Check if port 8000 is already in use

### Frontend won't start
- Install dependencies: `cd packages/dashboard && npm install`
- Check Node version: `node --version` (should be 18+)
- Check if port 5173 is already in use

### Audio not playing
- Check browser console for errors
- Verify audio endpoint: `curl http://localhost:8000/api/v1/audio/play/{incident_id}`
- Check `packages/api/audio_cache/` directory exists and has files
- Ensure browser allows autoplay (some browsers block it)

### WebSocket not connecting
- Check backend logs for WebSocket errors
- Verify WebSocket endpoint: `wscat -c ws://localhost:8000/ws`
- Check browser console for connection errors
- Ensure CORS is configured correctly

### Map not updating
- Check browser console for errors
- Verify incidents have location data (`latitude` and `longitude`)
- Check WebSocket messages are being received
- Try refreshing the page

## Environment Variables (Optional)

The app works in **DEMO/MOCK mode** by default (no external services needed).

To use real services, create `packages/api/.env`:
```env
MODE=REAL
MONGODB_URI=your_mongodb_uri
USE_REAL_MONGO=true
OPENROUTER_API_KEY=your_key
USE_REAL_LLM=true
SOLANA_RPC_URL=your_rpc_url
USE_REAL_SOLANA=true
ELEVENLABS_API_KEY=your_key
USE_REAL_ELEVENLABS=true
```

## Quick Test Script

Save this as `test_all.sh` (or `test_all.ps1` for PowerShell):

```bash
#!/bin/bash
echo "Testing AeroGuard.tech API..."

echo "1. Testing /health..."
curl -s http://localhost:8000/health | jq .

echo "2. Testing /ready..."
curl -s http://localhost:8000/ready | jq .

echo "3. Creating test incident..."
INCIDENT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "severity": "critical",
    "location": {"latitude": 45.4215, "longitude": -75.6972}
  }')
echo $INCIDENT_RESPONSE | jq .

INCIDENT_ID=$(echo $INCIDENT_RESPONSE | jq -r '.incident_id')
echo "4. Testing audio for incident: $INCIDENT_ID"
curl -s -I http://localhost:8000/api/v1/audio/play/$INCIDENT_ID | head -1

echo "5. Testing metrics..."
curl -s http://localhost:8000/metrics | jq .

echo "✅ All tests complete!"
```

Run with: `bash test_all.sh` (or `powershell -ExecutionPolicy Bypass -File test_all.ps1`)
