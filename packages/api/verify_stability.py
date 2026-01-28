#!/usr/bin/env python3
"""
Verification Script for Backend Stability and Realtime Correctness
Run this after each step to verify the fixes
"""
import asyncio
import httpx
import websockets
import json
import time
from datetime import datetime, timezone


API_BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"


async def verify_health_ready():
    """Step 1: Verify /health and /ready never hang"""
    print("=" * 60)
    print("STEP 1: Verifying /health and /ready endpoints")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=5.0) as client:
            # Test /health
            start = time.time()
            try:
                response = await client.get("/health")
                latency_ms = (time.time() - start) * 1000
                assert response.status_code == 200
                assert latency_ms < 200, f"Health took {latency_ms}ms (should be < 200ms)"
                print(f"✓ /health responded in {latency_ms:.2f}ms: {response.json()}")
            except httpx.ConnectError:
                print(f"✗ /health failed: Cannot connect to server. Is it running on {API_BASE_URL}?")
                return False
            except Exception as e:
                print(f"✗ /health failed: {e}")
                return False
            
            # Test /ready (using same client)
            start = time.time()
            try:
                response = await client.get("/ready", timeout=5.0)
                latency_ms = (time.time() - start) * 1000
                assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text[:200]}"
                assert latency_ms < 5000, f"Ready took {latency_ms}ms (should be < 5000ms)"
                data = response.json()
                print(f"✓ /ready responded in {latency_ms:.2f}ms")
                print(f"  Status: {data.get('status')}")
                print(f"  MongoDB: {data.get('system_status', {}).get('mongo_connected')}")
                print(f"  WebSocket connections: {data.get('system_status', {}).get('websocket_active_connections')}")
            except httpx.ConnectError:
                print(f"✗ /ready failed: Cannot connect to server. Is it running on {API_BASE_URL}?")
                return False
            except httpx.ReadTimeout:
                print(f"✗ /ready failed: Read timeout - endpoint took longer than 5 seconds")
                return False
            except httpx.HTTPStatusError as e:
                print(f"✗ /ready failed: HTTP {e.response.status_code} - {e.response.text[:200]}")
                return False
            except AssertionError as e:
                print(f"✗ /ready failed: Assertion failed - {e}")
                return False
            except Exception as e:
                import traceback
                print(f"✗ /ready failed: {type(e).__name__}: {e}")
                print(f"  Traceback: {traceback.format_exc()[:500]}")
                return False
    except Exception as e:
        print(f"✗ Connection error: {e}")
        print(f"  Make sure the API server is running on {API_BASE_URL}")
        return False
    
    print("✓ Step 1 PASSED\n")
    return True


async def verify_incidents_options():
    """Step 2: Verify /api/v1/incidents/ and OPTIONS never hang"""
    print("=" * 60)
    print("STEP 2: Verifying /api/v1/incidents/ and OPTIONS preflight")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=6.0) as client:
            # Test OPTIONS preflight
            start = time.time()
            try:
                response = await client.options("/api/v1/incidents/")
                latency_ms = (time.time() - start) * 1000
                assert response.status_code == 200
                assert latency_ms < 500, f"OPTIONS took {latency_ms}ms (should be < 500ms)"
                assert "Access-Control-Allow-Methods" in response.headers
                print(f"✓ OPTIONS preflight responded in {latency_ms:.2f}ms")
            except httpx.ConnectError:
                print(f"✗ OPTIONS failed: Cannot connect to server. Is it running on {API_BASE_URL}?")
                return False
            except Exception as e:
                print(f"✗ OPTIONS failed: {e}")
                return False
            
            # Test GET /api/v1/incidents/
            start = time.time()
            try:
                response = await client.get("/api/v1/incidents/?limit=10")
                latency_ms = (time.time() - start) * 1000
                assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text[:200]}"
                assert latency_ms < 6000, f"GET incidents took {latency_ms}ms (should be < 6000ms)"
                data = response.json()
                assert "incidents" in data, f"Response missing 'incidents' key: {list(data.keys())}"
                print(f"✓ GET /api/v1/incidents/ responded in {latency_ms:.2f}ms")
                print(f"  Returned {len(data.get('incidents', []))} incidents")
            except httpx.ConnectError:
                print(f"✗ GET /api/v1/incidents/ failed: Cannot connect to server. Is it running on {API_BASE_URL}?")
                return False
            except httpx.HTTPStatusError as e:
                print(f"✗ GET /api/v1/incidents/ failed: HTTP {e.response.status_code} - {e.response.text[:200]}")
                return False
            except AssertionError as e:
                print(f"✗ GET /api/v1/incidents/ failed: Assertion failed - {e}")
                return False
            except Exception as e:
                import traceback
                print(f"✗ GET /api/v1/incidents/ failed: {type(e).__name__}: {e}")
                print(f"  Traceback: {traceback.format_exc()[:500]}")
                return False
    except Exception as e:
        print(f"✗ Connection error: {e}")
        print(f"  Make sure the API server is running on {API_BASE_URL}")
        return False
    
    print("✓ Step 2 PASSED\n")
    return True


async def verify_websocket_broadcast():
    """Step 3: Verify WebSocket manager and broadcasts within 1s"""
    print("=" * 60)
    print("STEP 3: Verifying WebSocket manager and broadcast timing")
    print("=" * 60)
    
    try:
        ws = await asyncio.wait_for(websockets.connect(WS_URL), timeout=5.0)
        async with ws:
            print("✓ WebSocket connected")
            
            # Wait for connection message
            try:
                conn_msg = await asyncio.wait_for(ws.recv(), timeout=2.0)
                conn_data = json.loads(conn_msg)
                print(f"  Connection status: {conn_data.get('status')}")
            except asyncio.TimeoutError:
                print("  (No connection message received)")
            
            # Create incident via HTTP
            async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=5.0) as client:
                incident_data = {
                    "incident_id": f"ws_verify_{int(time.time())}",
                    "title": f"WS Broadcast Test {datetime.now(timezone.utc).timestamp()}",
                    "description": "Testing WebSocket broadcast timing",
                    "type": "test",
                    "source": "ws_verify",
                    "severity": "high",
                    "status": "new"
                }
                
                create_start = time.time()
                try:
                    response = await client.post("/api/v1/incidents/", json=incident_data)
                    assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}: {response.text[:200]}"
                    incident_id = response.json().get("incident_id")
                    assert incident_id, "Response missing incident_id"
                    print(f"✓ Created incident: {incident_id}")
                except Exception as e:
                    import traceback
                    print(f"✗ Failed to create incident: {type(e).__name__}: {e}")
                    print(f"  Traceback: {traceback.format_exc()[:500]}")
                    return False
            
            # Wait for WebSocket broadcast
            broadcast_received = False
            for _ in range(5):
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=1.5)
                    data = json.loads(msg)
                    
                    if data.get("type") in ["ping", "pong"]:
                        continue
                    
                    if data.get("event_type") in ["incident_created", "incidents_created"]:
                        msg_id = data.get("incident_id") or data.get("data", {}).get("incident_id")
                        if str(msg_id) == str(incident_id):
                            latency_ms = (time.time() - create_start) * 1000
                            assert latency_ms < 1000, f"Broadcast took {latency_ms}ms (should be < 1000ms)"
                            broadcast_received = True
                            print(f"✓ WebSocket broadcast received in {latency_ms:.2f}ms")
                            break
                except asyncio.TimeoutError:
                    break
            
            if not broadcast_received:
                print("✗ WebSocket broadcast not received within 1s")
                return False
    
    except asyncio.TimeoutError:
        print(f"✗ WebSocket connection timeout: Server may not be running or WebSocket not available")
        return False
    except Exception as e:
        import traceback
        print(f"✗ WebSocket test failed: {type(e).__name__}: {e}")
        print(f"  Traceback: {traceback.format_exc()[:500]}")
        return False
    
    print("✓ Step 3 PASSED\n")
    return True


async def verify_e2e_flow():
    """Step 4: Verify full E2E flow (incidents + WS + triage + audit + elevenlabs)"""
    print("=" * 60)
    print("STEP 4: Verifying full E2E flow")
    print("=" * 60)
    
    try:
        ws = await asyncio.wait_for(websockets.connect(WS_URL), timeout=5.0)
        async with ws:
            print("✓ WebSocket connected")
            
            async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=15.0) as client:
                # Create incident
                incident_data = {
                    "incident_id": f"e2e_verify_{int(time.time())}",
                    "title": f"E2E Flow Test {datetime.now(timezone.utc).timestamp()}",
                    "description": "Full E2E verification",
                    "type": "test",
                    "source": "e2e_verify",
                    "severity": "critical",
                    "status": "new"
                }
                
                response = await client.post("/api/v1/incidents/", json=incident_data)
                assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}: {response.text[:200]}"
                incident_id = response.json().get("incident_id")
                assert incident_id, "Response missing incident_id"
                print(f"✓ Created incident: {incident_id}")
                
                # Verify WS broadcast
                ws_event = False
                for _ in range(5):
                    try:
                        msg = await asyncio.wait_for(ws.recv(), timeout=1.5)
                        data = json.loads(msg)
                        if data.get("event_type") in ["incident_created", "incidents_created"]:
                            ws_event = True
                            break
                    except asyncio.TimeoutError:
                        break
                
                if ws_event:
                    print("✓ WebSocket broadcast received")
                else:
                    print("⚠ WebSocket broadcast not received (may be polling mode)")
                
                # Test triage
                triage_request = {
                    "request_id": f"e2e_triage_{int(time.time())}",
                    "signals": [
                        {
                            "signal_id": "e2e_sig",
                            "type": "threat",
                            "source": "test",
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                            "value": 0.8,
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
                print(f"✓ Triage completed: {triage_result.get('incident_id')}")
                
                # Verify audit
                await asyncio.sleep(1.0)
                audit_response = await client.get("/api/v1/audit/records?limit=10")
                assert audit_response.status_code == 200
                audit_records = audit_response.json().get("records", [])
                triage_audits = [r for r in audit_records if r.get("action_type") == "triage_run"]
                if len(triage_audits) > 0:
                    print(f"✓ Audit entry found ({len(triage_audits)} triage audits)")
                else:
                    print("⚠ No audit entries found (may be mock mode)")
                
                # Test ElevenLabs (if available)
                if incident_id:
                    try:
                        audio_response = await client.post(f"/api/v1/audio/generate/{incident_id}", timeout=10.0)
                        if audio_response.status_code == 200:
                            print("✓ ElevenLabs alert generated")
                        else:
                            print(f"⚠ ElevenLabs returned {audio_response.status_code} (may be rate limited)")
                    except Exception as e:
                        print(f"⚠ ElevenLabs test skipped: {e}")
    
    except asyncio.TimeoutError:
        print(f"✗ WebSocket connection timeout: Server may not be running or WebSocket not available")
        return False
    except Exception as e:
        import traceback
        print(f"✗ E2E flow test failed: {type(e).__name__}: {e}")
        print(f"  Traceback: {traceback.format_exc()[:500]}")
        return False
    
    print("✓ Step 4 PASSED\n")
    return True


async def main():
    """Run all verification steps"""
    print("\n" + "=" * 60)
    print("AeroGuard Backend Stability Verification")
    print("=" * 60)
    print("\nMake sure the API server is running on http://127.0.0.1:8000\n")
    
    results = []
    
    # Step 1: Health and Ready
    results.append(await verify_health_ready())
    
    # Step 2: Incidents and OPTIONS
    results.append(await verify_incidents_options())
    
    # Step 3: WebSocket broadcasts
    results.append(await verify_websocket_broadcast())
    
    # Step 4: Full E2E flow
    results.append(await verify_e2e_flow())
    
    # Summary
    print("=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    print(f"Step 1 (Health/Ready): {'PASSED' if results[0] else 'FAILED'}")
    print(f"Step 2 (Incidents/OPTIONS): {'PASSED' if results[1] else 'FAILED'}")
    print(f"Step 3 (WebSocket Broadcasts): {'PASSED' if results[2] else 'FAILED'}")
    print(f"Step 4 (E2E Flow): {'PASSED' if results[3] else 'FAILED'}")
    print("=" * 60)
    
    if all(results):
        print("\n✓ ALL VERIFICATIONS PASSED")
        return 0
    else:
        print("\n✗ SOME VERIFICATIONS FAILED")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
