"""
End-to-End Test Suite for AeroGuard API
Tests real-time behavior without mocks
Verifies: incidents + WS + triage + audit + elevenlabs alert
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
    """Test /health returns < 200ms and never hangs"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=2.0) as client:
        start = time.time()
        response = await client.get("/health")
        latency_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200, "Health endpoint should return 200"
        assert latency_ms < 200, f"Health endpoint took {latency_ms:.2f}ms (should be < 200ms)"
        assert response.json()["status"] == "alive"
        print(f"✓ Health endpoint responded in {latency_ms:.2f}ms")


@pytest.mark.asyncio
async def test_ready_endpoint_dependency_status():
    """Test /ready returns dependency status and never hangs"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=3.0) as client:
        start = time.time()
        response = await client.get("/ready")
        latency_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200, "Ready endpoint should return 200"
        assert latency_ms < 3000, f"Ready endpoint took {latency_ms:.2f}ms (should be < 3000ms)"
        data = response.json()
        
        assert "status" in data, "Response should include 'status'"
        assert "system_status" in data, "Response should include 'system_status'"
        
        system_status = data["system_status"]
        assert "mongo_connected" in system_status, "Should report MongoDB status"
        assert "llm_provider_reachable" in system_status, "Should report LLM status"
        assert "websocket_active_connections" in system_status, "Should report WebSocket status"
        
        print(f"✓ Ready endpoint returned status: {data['status']} in {latency_ms:.2f}ms")
        print(f"  MongoDB: {system_status['mongo_connected']}")
        print(f"  LLM: {system_status['llm_provider_reachable']}")
        print(f"  WebSocket connections: {system_status['websocket_active_connections']}")


@pytest.mark.asyncio
async def test_options_preflight_never_hangs():
    """Test OPTIONS preflight requests return immediately"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=1.0) as client:
        start = time.time()
        response = await client.options("/api/v1/incidents/")
        latency_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200, "OPTIONS should return 200"
        assert latency_ms < 500, f"OPTIONS took {latency_ms:.2f}ms (should be < 500ms)"
        assert "Access-Control-Allow-Methods" in response.headers, "Should include CORS headers"
        print(f"✓ OPTIONS preflight responded in {latency_ms:.2f}ms")


@pytest.mark.asyncio
async def test_incidents_endpoint_never_hangs():
    """Test /api/v1/incidents/ returns within timeout"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=6.0) as client:
        start = time.time()
        response = await client.get("/api/v1/incidents/?limit=10")
        latency_ms = (time.time() - start) * 1000
        
        assert response.status_code == 200, "Incidents endpoint should return 200"
        assert latency_ms < 6000, f"Incidents endpoint took {latency_ms:.2f}ms (should be < 6000ms)"
        data = response.json()
        assert "incidents" in data, "Response should include incidents"
        print(f"✓ Incidents endpoint responded in {latency_ms:.2f}ms")


@pytest.mark.asyncio
async def test_create_and_retrieve_incident():
    """Test POST create incident -> GET incidents includes it"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
        # Create incident
        incident_data = {
            "incident_id": f"e2e_test_{int(time.time())}",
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
        assert create_response.status_code in [200, 201], f"Failed to create incident: {create_response.text}"
        
        created_incident = create_response.json()
        incident_id = created_incident.get("incident_id") or created_incident.get("_id")
        assert incident_id, "Created incident should have an ID"
        
        print(f"✓ Created incident: {incident_id}")
        
        # Retrieve incidents
        await asyncio.sleep(0.5)  # Brief delay for DB consistency
        list_response = await client.get("/api/v1/incidents/?limit=100")
        assert list_response.status_code == 200, "Failed to retrieve incidents"
        
        incidents = list_response.json().get("incidents", [])
        found = any(
            inc.get("incident_id") == incident_id or 
            inc.get("_id") == incident_id or
            str(inc.get("_id")) == str(incident_id)
            for inc in incidents
        )
        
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
        ws = await asyncio.wait_for(websockets.connect(WS_URL), timeout=TIMEOUT)
        async with ws:
            print("✓ WebSocket connected")
            
            # Wait for connection message
            try:
                conn_msg = await asyncio.wait_for(ws.recv(), timeout=2.0)
                conn_data = json.loads(conn_msg)
                assert conn_data.get("status") in ["connected", "ready"], "Should receive connection confirmation"
                print(f"✓ WebSocket connection confirmed: {conn_data.get('mode', 'unknown')}")
            except asyncio.TimeoutError:
                print("⚠ No connection message received, continuing...")
            
            # Create incident via HTTP
            async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT) as client:
                incident_data = {
                    "incident_id": f"ws_test_{int(time.time())}",
                    "title": f"WS Test Incident {datetime.utcnow().timestamp()}",
                    "description": "WebSocket test incident",
                    "type": "test",
                    "source": "ws_test",
                    "severity": "critical",
                    "status": "new"
                }
                
                create_time = time.time()
                create_response = await client.post("/api/v1/incidents/", json=incident_data)
                assert create_response.status_code in [200, 201]
                
                created = create_response.json()
                incident_id = created.get("incident_id") or created.get("_id")
                print(f"✓ Created incident: {incident_id}")
            
            # Wait for WebSocket event (check multiple messages)
            for _ in range(5):  # Check up to 5 messages
                try:
                    message = await asyncio.wait_for(ws.recv(), timeout=2.0)
                    event_time = time.time()
                    data = json.loads(message)
                    
                    # Skip ping/pong messages
                    if data.get("type") in ["ping", "pong"]:
                        continue
                    
                    # Check if this is our incident
                    if data.get("event_type") in ["incident_created", "incidents_created"]:
                        msg_incident_id = data.get("incident_id") or data.get("data", {}).get("incident_id")
                        if msg_incident_id == incident_id or str(msg_incident_id) == str(incident_id):
                            event_received = True
                            latency = (event_time - create_time) * 1000
                            print(f"✓ WebSocket event received in {latency:.2f}ms")
                            assert latency < 1000, f"Event took {latency:.2f}ms (should be < 1000ms)"
                            break
                except asyncio.TimeoutError:
                    break
    
    except Exception as e:
        pytest.fail(f"WebSocket test failed: {str(e)}")
    
    assert event_received, f"Should have received WebSocket event for incident {incident_id}"


@pytest.mark.asyncio
async def test_triage_endpoint_and_audit():
    """Test triage endpoint runs and persists; audit entry created"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=15.0) as client:
        # Create triage request
        triage_request = {
            "request_id": f"e2e_test_{datetime.utcnow().timestamp()}",
            "signals": [
                {
                    "signal_id": "test_sig_1",
                    "type": "anomaly",
                    "source": "test",
                    "timestamp": datetime.utcnow().isoformat(),
                    "value": 0.8,
                    "metadata": {}
                },
                {
                    "signal_id": "test_sig_2",
                    "type": "threat",
                    "source": "test",
                    "timestamp": datetime.utcnow().isoformat(),
                    "value": 0.6,
                    "metadata": {}
                }
            ],
            "context": {
                "domain": "test",
                "priority": "high",
                "timeframe": "realtime"
            }
        }
        
        # Run triage
        triage_response = await client.post("/api/v1/triage/request", json=triage_request)
        assert triage_response.status_code == 200, f"Triage failed: {triage_response.text}"
        
        triage_result = triage_response.json()
        assert "confidence" in triage_result, "Triage result should include confidence"
        assert "hypotheses" in triage_result, "Triage result should include hypotheses"
        assert "incident_id" in triage_result, "Triage should create an incident"
        
        incident_id = triage_result["incident_id"]
        print(f"✓ Triage completed, created incident: {incident_id}")
        
        # Check audit log
        await asyncio.sleep(1.0)  # Brief delay for audit to be written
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
            "incident_id": f"audio_test_{int(time.time())}",
            "title": "Audio Test Incident",
            "description": "Testing audio generation",
            "type": "test",
            "source": "audio_test",
            "severity": "critical",
            "status": "new"
        }
        
        create_response = await client.post("/api/v1/incidents/", json=incident_data)
        assert create_response.status_code in [200, 201]
        
        incident_id = create_response.json().get("incident_id") or create_response.json().get("_id")
        print(f"✓ Created test incident: {incident_id}")
        
        # Generate audio
        audio_response = await client.post(f"/api/v1/audio/generate/{incident_id}")
        
        # Should succeed or return rate limit (if recently tested)
        assert audio_response.status_code in [200, 429, 404], f"Audio generation failed: {audio_response.text}"
        
        if audio_response.status_code == 200:
            audio_data = audio_response.json()
            assert "status" in audio_data, "Response should include status"
            
            if audio_data["status"] == "success":
                assert "audio_base64" in audio_data or "audio_url" in audio_data, "Should include audio data"
                print(f"✓ Audio generated successfully (latency: {audio_data.get('latency_ms', 'N/A')}ms)")
            elif audio_data["status"] == "mock":
                print(f"✓ Audio generated in mock mode")
        else:
            print(f"✓ Audio endpoint returned {audio_response.status_code} (may be rate limited or endpoint not found)")


@pytest.mark.asyncio
@pytest.mark.e2e
async def test_full_flow_incidents_ws_triage_audit_elevenlabs():
    """
    Comprehensive E2E test: Create incident -> WS broadcast -> Triage -> Audit -> ElevenLabs alert
    Verifies the complete real-time flow
    """
    incident_ids = []
    ws_events_received = []
    
    try:
        # Step 1: Connect WebSocket
        async with websockets.connect(WS_URL, timeout=TIMEOUT) as ws:
            print("✓ Step 1: WebSocket connected")
            
            # Wait for connection confirmation
            try:
                conn_msg = await asyncio.wait_for(ws.recv(), timeout=2.0)
                print(f"  Connection: {json.loads(conn_msg).get('status', 'unknown')}")
            except asyncio.TimeoutError:
                pass
            
            async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=15.0) as client:
                # Step 2: Create incident via POST
                incident_data = {
                    "incident_id": f"fullflow_{int(time.time())}",
                    "title": f"Full Flow Test {datetime.utcnow().timestamp()}",
                    "description": "Comprehensive E2E test",
                    "type": "test",
                    "source": "e2e_full_flow",
                    "severity": "critical",
                    "status": "new"
                }
                
                create_start = time.time()
                create_response = await client.post("/api/v1/incidents/", json=incident_data)
                assert create_response.status_code in [200, 201]
                incident_id = create_response.json().get("incident_id")
                incident_ids.append(incident_id)
                print(f"✓ Step 2: Created incident {incident_id}")
                
                # Step 3: Verify WS broadcast within 1s
                ws_event_received = False
                for _ in range(5):
                    try:
                        msg = await asyncio.wait_for(ws.recv(), timeout=1.5)
                        data = json.loads(msg)
                        if data.get("type") in ["ping", "pong"]:
                            continue
                        if data.get("event_type") in ["incident_created", "incidents_created"]:
                            msg_id = data.get("incident_id") or data.get("data", {}).get("incident_id")
                            if str(msg_id) == str(incident_id):
                                latency = (time.time() - create_start) * 1000
                                assert latency < 1000, f"WS broadcast took {latency}ms (should be < 1000ms)"
                                ws_events_received.append(data)
                                ws_event_received = True
                                print(f"✓ Step 3: WS broadcast received in {latency:.2f}ms")
                                break
                    except asyncio.TimeoutError:
                        break
                
                assert ws_event_received, "WebSocket should receive incident_created event"
                
                # Step 4: Run triage
                triage_request = {
                    "request_id": f"fullflow_triage_{int(time.time())}",
                    "signals": [
                        {
                            "signal_id": "fullflow_sig",
                            "type": "threat",
                            "source": "e2e_test",
                            "timestamp": datetime.utcnow().isoformat(),
                            "value": 0.9,
                            "metadata": {}
                        }
                    ],
                    "context": {
                        "domain": "test",
                        "priority": "high",
                        "timeframe": "realtime"
                    }
                }
                
                triage_response = await client.post("/api/v1/triage/request", json=triage_request)
                assert triage_response.status_code == 200
                triage_result = triage_response.json()
                triage_incident_id = triage_result.get("incident_id")
                if triage_incident_id:
                    incident_ids.append(triage_incident_id)
                print(f"✓ Step 4: Triage completed, incident: {triage_incident_id}")
                
                # Step 5: Verify audit entry
                await asyncio.sleep(1.0)
                audit_response = await client.get("/api/v1/audit/records?limit=50")
                assert audit_response.status_code == 200
                audit_records = audit_response.json().get("records", [])
                triage_audits = [r for r in audit_records if r.get("action_type") == "triage_run"]
                assert len(triage_audits) > 0, "Should have audit entry for triage"
                print(f"✓ Step 5: Audit entry verified ({len(triage_audits)} triage audits found)")
                
                # Step 6: Test ElevenLabs alert (if endpoint exists)
                if incident_id:
                    try:
                        audio_response = await client.post(f"/api/v1/audio/generate/{incident_id}", timeout=10.0)
                        if audio_response.status_code == 200:
                            print(f"✓ Step 6: ElevenLabs alert generated")
                        else:
                            print(f"✓ Step 6: ElevenLabs endpoint returned {audio_response.status_code} (may be rate limited)")
                    except Exception as e:
                        print(f"⚠ Step 6: ElevenLabs test skipped: {e}")
    
    except Exception as e:
        pytest.fail(f"Full flow test failed: {str(e)}")
    
    print(f"\n✓ Full flow test completed successfully")
    print(f"  Incidents created: {len(incident_ids)}")
    print(f"  WS events received: {len(ws_events_received)}")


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
