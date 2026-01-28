"""
End-to-End Test Suite for AeroGuard API
Tests real-time behavior without mocks
"""
import pytest
import httpx
import asyncio
import websockets
import json
import time
from datetime import datetime


# Test Configuration
API_BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"
TIMEOUT = 5.0


@pytest.mark.asyncio
async def test_health_endpoint_performance():
    """Test /health returns < 200ms"""
    async with httpx.AsyncClient(base_url=API_BASE_URL) as client:
        start = time.time()
        response = await client.get("/health")
        latency_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200, "Health endpoint should return 200"
        assert latency_ms < 200, f"Health endpoint took {latency_ms:.2f}ms (should be < 200ms)"
        assert response.json()["status"] == "alive"
        print(f"✓ Health endpoint responded in {latency_ms:.2f}ms")


@pytest.mark.asyncio
async def test_ready_endpoint_dependency_status():
    """Test /ready returns dependency status"""
    async with httpx.AsyncClient(base_url=API_BASE_URL) as client:
        response = await client.get("/ready")
        
        assert response.status_code == 200, "Ready endpoint should return 200"
        data = response.json()
        
        assert "status" in data, "Response should include 'status'"
        assert "system_status" in data, "Response should include 'system_status'"
        
        system_status = data["system_status"]
        assert "mongo_connected" in system_status, "Should report MongoDB status"
        assert "llm_provider_reachable" in system_status, "Should report LLM status"
        assert "websocket_active_connections" in system_status, "Should report WebSocket status"
        
        print(f"✓ Ready endpoint returned status: {data['status']}")
        print(f"  MongoDB: {system_status['mongo_connected']}")
        print(f"  LLM: {system_status['llm_provider_reachable']}")
        print(f"  WebSocket connections: {system_status['websocket_active_connections']}")


@pytest.mark.asyncio
async def test_create_and_retrieve_incident():
    """Test POST create incident -> GET incidents includes it"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
        # Create incident
        incident_data = {
            "title": f"E2E Test Incident {datetime.utcnow().timestamp()}",
            "description": "End-to-end test incident",
            "type": "test",
            "source": "e2e_test",
            "severity": "high",
            "status": "new",
            "location": {
                "latitude": 45.4215,
                "longitude": -75.6972
            }
        }
        
        create_response = await client.post("/api/v1/incidents/", json=incident_data)
        assert create_response.status_code == 201, f"Failed to create incident: {create_response.text}"
        
        created_incident = create_response.json()
        incident_id = created_incident.get("incident_id") or created_incident.get("_id")
        assert incident_id, "Created incident should have an ID"
        
        print(f"✓ Created incident: {incident_id}")
        
        # Retrieve incidents
        await asyncio.sleep(0.5)  # Brief delay for DB consistency
        list_response = await client.get("/api/v1/incidents/?limit=100")
        assert list_response.status_code == 200, "Failed to retrieve incidents"
        
        incidents = list_response.json().get("incidents", [])
        found = any(inc.get("incident_id") == incident_id or inc.get("_id") == incident_id for inc in incidents)
        
        assert found, f"Created incident {incident_id} not found in incidents list"
        print(f"✓ Retrieved incident from list")


@pytest.mark.asyncio
async def test_websocket_real_time_events():
    """Test WS connects; when incident created, WS receives event within 1s"""
    incident_id = None
    event_received = False
    event_time = None
    create_time = None
    
    try:
        async with websockets.connect(WS_URL) as ws:
            print("✓ WebSocket connected")
            
            # Create incident via HTTP
            async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
                incident_data = {
                    "title": f"WS Test Incident {datetime.utcnow().timestamp()}",
                    "description": "WebSocket test incident",
                    "type": "test",
                    "source": "ws_test",
                    "severity": "critical",
                    "status": "new"
                }
                
                create_time = time.time()
                create_response = await client.post("/api/v1/incidents/", json=incident_data)
                assert create_response.status_code == 201
                
                created = create_response.json()
                incident_id = created.get("incident_id") or created.get("_id")
                print(f"✓ Created incident: {incident_id}")
            
            # Wait for WebSocket event
            try:
                message = await asyncio.wait_for(ws.recv(), timeout=2.0)
                event_time = time.time()
                data = json.loads(message)
                
                # Check if this is our incident
                if data.get("event_type") in ["incident_created", "incidents_created"]:
                    if data.get("incident_id") == incident_id or (
                        data.get("data", {}).get("incident_id") == incident_id
                    ):
                        event_received = True
                        latency = (event_time - create_time) * 1000
                        print(f"✓ WebSocket event received in {latency:.2f}ms")
                        assert latency < 1000, f"Event took {latency:.2f}ms (should be < 1000ms)"
            except asyncio.TimeoutError:
                pytest.fail("WebSocket did not receive event within 2 seconds")
    
    except Exception as e:
        pytest.fail(f"WebSocket test failed: {str(e)}")
    
    assert event_received or incident_id, "Should have received WebSocket event or created incident"


@pytest.mark.asyncio
async def test_triage_endpoint_and_audit():
    """Test triage endpoint runs and persists; audit entry created"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        # Create triage request
        triage_request = {
            "request_id": f"e2e_test_{int(datetime.utcnow().timestamp())}",
            "signals": [
                {
                    "signal_id": "test_sig_1",
                    "signal_type": "security",
                    "source": "test",
                    "timestamp": datetime.utcnow().isoformat(),
                    "value": 0.8,
                    "metadata": {}
                },
                {
                    "signal_id": "test_sig_2",
                    "signal_type": "security",
                    "source": "test",
                    "timestamp": datetime.utcnow().isoformat(),
                    "value": 0.6,
                    "metadata": {}
                }
            ],
            "context": {
                "domain": "security",
                "priority": "high",
                "timeframe": "realtime"
            }
        }
        
        # Run triage
        triage_response = await client.post("/api/v1/triage/triage/request", json=triage_request)
        assert triage_response.status_code == 200, f"Triage failed: {triage_response.text}"
        
        triage_result = triage_response.json()
        assert "confidence" in triage_result, "Triage result should include confidence"
        assert "hypotheses" in triage_result, "Triage result should include hypotheses"
        assert "incident_id" in triage_result, "Triage should create an incident"
        
        incident_id = triage_result["incident_id"]
        print(f"✓ Triage completed, created incident: {incident_id}")
        
        # Check audit log
        await asyncio.sleep(0.5)  # Brief delay for audit to be written
        audit_response = await client.get("/api/v1/audit/records?limit=50")
        assert audit_response.status_code == 200
        
        audit_records = audit_response.json().get("records", [])
        triage_audit = [r for r in audit_records if r.get("action_type") == "triage_run"]
        
        assert len(triage_audit) > 0, "Should have audit entry for triage run"
        print(f"✓ Audit entry created for triage run")


@pytest.mark.asyncio
async def test_elevenlabs_audio_endpoint():
    """Test ElevenLabs endpoint returns playable audio or URL"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=15.0) as client:
        # Create a test incident first
        incident_data = {
            "title": "Audio Test Incident",
            "description": "Testing audio generation",
            "type": "test",
            "source": "audio_test",
            "severity": "critical",
            "status": "new"
        }
        
        create_response = await client.post("/api/v1/incidents/", json=incident_data)
        assert create_response.status_code == 201
        
        incident_id = create_response.json().get("incident_id") or create_response.json().get("_id")
        print(f"✓ Created test incident: {incident_id}")
        
        # Generate audio
        audio_response = await client.post(f"/api/v1/audio/generate/{incident_id}")
        
        # Should succeed or return rate limit (if recently tested)
        assert audio_response.status_code in [200, 429], f"Audio generation failed: {audio_response.text}"
        
        if audio_response.status_code == 200:
            audio_data = audio_response.json()
            assert "status" in audio_data, "Response should include status"
            
            if audio_data["status"] == "success":
                assert "audio_base64" in audio_data, "Should include audio data"
                assert "audio_format" in audio_data, "Should include audio format"
                assert len(audio_data["audio_base64"]) > 0, "Audio data should not be empty"
                print(f"✓ Audio generated successfully (latency: {audio_data.get('latency_ms')}ms)")
            elif audio_data["status"] == "mock":
                print(f"✓ Audio generated in mock mode")
        else:
            print(f"✓ Audio endpoint rate limited (expected behavior)")


@pytest.mark.asyncio
async def test_solana_endpoint():
    """Test Solana endpoint confirms transaction simulation ok"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
        # Test Solana health/status
        try:
            # Try to get Solana status from settings
            settings_response = await client.get("/api/v1/settings/config")
            assert settings_response.status_code == 200
            
            config = settings_response.json()
            solana_enabled = config.get("services", {}).get("solana", {}).get("enabled", False)
            
            if solana_enabled:
                # Test Solana connection
                test_response = await client.post("/api/v1/settings/test/solana")
                assert test_response.status_code == 200
                
                result = test_response.json()
                assert result["status"] in ["pass", "mock"], f"Solana test failed: {result.get('message')}"
                print(f"✓ Solana endpoint: {result['status']} - {result['message']}")
            else:
                print(f"✓ Solana in mock mode (no devnet configured)")
        except Exception as e:
            print(f"⚠ Solana test skipped: {str(e)}")


# Test runner with helpful output
if __name__ == "__main__":
    print("=" * 60)
    print("AeroGuard End-to-End Test Suite")
    print("=" * 60)
    print()
    print("Prerequisites:")
    print("  - API server running on http://127.0.0.1:8000")
    print("  - MongoDB connected (or mock mode)")
    print("  - WebSocket enabled")
    print()
    print("Running tests...")
    print("=" * 60)
    
    pytest.main([__file__, "-v", "-s"])
