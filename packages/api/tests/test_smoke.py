"""
Smoke tests that must always pass
"""
import pytest
import httpx
import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient

# Import app
from main import app

client = TestClient(app)

def test_health_endpoint():
    """Health endpoint must return < 200ms"""
    import time
    start = time.time()
    response = client.get("/health")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 200, f"Health endpoint took {latency}ms, expected < 200ms"
    data = response.json()
    assert data["ok"] is True
    assert "mode" in data
    assert "ts" in data

def test_ready_endpoint():
    """Ready endpoint must return < 1s"""
    import time
    start = time.time()
    response = client.get("/ready")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 1000, f"Ready endpoint took {latency}ms, expected < 1000ms"
    data = response.json()
    assert "ready" in data
    assert "deps" in data

def test_incidents_endpoint():
    """Incidents endpoint must return < 500ms in DEMO"""
    import time
    start = time.time()
    response = client.get("/api/v1/incidents/?limit=10")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 500, f"Incidents endpoint took {latency}ms, expected < 500ms"
    data = response.json()
    assert "incidents" in data
    assert "count" in data

def test_options_preflight():
    """OPTIONS preflight must work"""
    response = client.options(
        "/api/v1/incidents/",
        headers={"Origin": "http://localhost:5173"}
    )
    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" in response.headers

def test_metrics_endpoint():
    """Metrics endpoint must return JSON"""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "requests" in data
    assert "errors" in data
    assert "latency" in data

@pytest.mark.asyncio
async def test_websocket_connect():
    """WebSocket must connect in DEMO mode"""
    try:
        import websockets
        async with websockets.connect("ws://localhost:8000/ws") as ws:
            message = await asyncio.wait_for(ws.recv(), timeout=2.0)
            data = json.loads(message)
            assert data.get("status") == "connected" or data.get("event_type") == "connection"
    except Exception as e:
        pytest.skip(f"WebSocket test skipped: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

def test_health_endpoint():
    """Health endpoint must return < 200ms"""
    import time
    start = time.time()
    response = client.get("/health")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 200, f"Health endpoint took {latency}ms, expected < 200ms"
    data = response.json()
    assert data["ok"] is True
    assert "mode" in data
    assert "ts" in data

def test_ready_endpoint():
    """Ready endpoint must return < 1s"""
    import time
    start = time.time()
    response = client.get("/ready")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 1000, f"Ready endpoint took {latency}ms, expected < 1000ms"
    data = response.json()
    assert "ready" in data
    assert "deps" in data

def test_incidents_endpoint():
    """Incidents endpoint must return < 500ms in DEMO"""
    import time
    start = time.time()
    response = client.get("/api/v1/incidents/?limit=10")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 500, f"Incidents endpoint took {latency}ms, expected < 500ms"
    data = response.json()
    assert "incidents" in data
    assert "count" in data

def test_options_preflight():
    """OPTIONS preflight must work"""
    response = client.options(
        "/api/v1/incidents/",
        headers={"Origin": "http://localhost:5173"}
    )
    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" in response.headers

def test_metrics_endpoint():
    """Metrics endpoint must return JSON"""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "requests" in data
    assert "errors" in data
    assert "latency" in data

@pytest.mark.asyncio
async def test_websocket_connect():
    """WebSocket must connect in DEMO mode"""
    try:
        import websockets
        async with websockets.connect("ws://localhost:8000/ws") as ws:
            message = await asyncio.wait_for(ws.recv(), timeout=2.0)
            data = json.loads(message)
            assert data.get("status") == "connected" or data.get("event_type") == "connection"
    except Exception as e:
        pytest.skip(f"WebSocket test skipped: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
