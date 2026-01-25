# MongoDB Change Streams Implementation

## Overview

Real-time change monitoring using MongoDB Change Streams with WebSocket support. Automatically falls back to polling if Change Streams unavailable, but maintains the same WebSocket interface.

## Architecture

### Change Stream Service
- Watches `incidents` and `audit` collections
- Detects Change Streams availability on startup
- Falls back to polling (2-second intervals) if Change Streams unavailable
- Maintains same event format regardless of method

### WebSocket Endpoint
- **Endpoint:** `ws://localhost:8000/ws` (or `wss://` for HTTPS)
- **Protocol:** Standard WebSocket
- **Events:** `incident_created`, `incident_updated`, `audit_created`

## Event Types

### incident_created
```json
{
  "event_type": "incident_created",
  "incident_id": "inc_001",
  "timestamp": "2024-01-24T10:00:00Z",
  "data": {
    "incident_id": "inc_001",
    "priority_score": 75,
    "hypotheses": [...],
    ...
  }
}
```

### incident_updated
```json
{
  "event_type": "incident_updated",
  "incident_id": "inc_001",
  "timestamp": "2024-01-24T10:05:00Z",
  "data": {
    "incident_id": "inc_001",
    "priority_score": 80,
    ...
  }
}
```

### audit_created
```json
{
  "event_type": "audit_created",
  "audit_id": "audit_001",
  "timestamp": "2024-01-24T10:00:00Z",
  "data": {
    "audit_id": "audit_001",
    "action_type": "triage_response",
    ...
  }
}
```

## Connection Message

On connection, client receives:
```json
{
  "event_type": "connection",
  "status": "connected",
  "mode": "change_streams",  // or "polling"
  "message": "Subscribed to change streams"
}
```

## Fallback Behavior

### Change Streams Available
- Real-time events as they occur
- Low latency (< 100ms)
- Efficient (no polling overhead)

### Change Streams Unavailable
- Automatic fallback to polling
- Polls every 2 seconds
- Same WebSocket interface
- Client sees `mode: "polling"` in connection message

### Mock Mode
- Always uses polling
- Simulates events from mock data
- Same interface for testing

## Dashboard Integration

The dashboard automatically:
1. Connects to WebSocket on load
2. Displays connection status
3. Shows mode (Change Streams vs Polling)
4. Updates UI when events received
5. Reconnects automatically on disconnect

## Usage

### JavaScript/TypeScript
```typescript
const ws = new WebSocket('ws://localhost:8000/ws')

ws.onmessage = (event) => {
  const message = JSON.parse(event.data)
  
  if (message.event_type === 'incident_created') {
    console.log('New incident:', message.incident_id)
    // Update UI
  }
}
```

### React Hook
```typescript
import { useWebSocket } from '../hooks/useWebSocket'

function MyComponent() {
  const { isConnected, lastMessage, mode } = useWebSocket()
  
  useEffect(() => {
    if (lastMessage?.event_type === 'incident_created') {
      // Handle new incident
    }
  }, [lastMessage])
}
```

## Testing

### Test Change Streams
1. Connect to WebSocket
2. Create an incident via API
3. Should receive `incident_created` event immediately

### Test Polling Fallback
1. Disable Change Streams (or use mock mode)
2. Connect to WebSocket
3. Should see `mode: "polling"` in connection message
4. Create incident - should receive event within 2 seconds

## Performance

- **Change Streams:** < 100ms latency, no polling overhead
- **Polling:** 2-second intervals, ~2s latency max
- **WebSocket:** Persistent connection, low overhead

## Monitoring

Connection status visible in:
- Dashboard header (connection indicator)
- WebSocket connection message
- Browser console logs

## Requirements

- MongoDB replica set or sharded cluster for Change Streams
- WebSocket support in browser
- FastAPI WebSocket support (included)

## Troubleshooting

**No events received:**
- Check MongoDB connection
- Verify collections exist
- Check browser console for errors

**Polling mode active:**
- Change Streams require replica set
- Check MongoDB configuration
- Verify collections are watched

**WebSocket disconnects:**
- Automatic reconnection after 3 seconds
- Check network connectivity
- Verify server is running

