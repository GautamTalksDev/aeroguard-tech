"""
Quick test script to verify endpoints are working
"""
import asyncio
import httpx
import json

async def test_endpoints():
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        print("=" * 60)
        print("Testing AeroGuard API Endpoints")
        print("=" * 60)
        
        # Test 1: Health endpoint
        print("\n[1] Testing /health...")
        try:
            response = await client.get(f"{base_url}/health")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.json()}")
        except Exception as e:
            print(f"   ERROR: {e}")
        
        # Test 2: Root endpoint
        print("\n[2] Testing /...")
        try:
            response = await client.get(f"{base_url}/")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.json()}")
        except Exception as e:
            print(f"   ERROR: {e}")
        
        # Test 3: Incidents endpoint
        print("\n[3] Testing /api/v1/incidents...")
        try:
            response = await client.get(f"{base_url}/api/v1/incidents?limit=5", timeout=10.0)
            print(f"   Status: {response.status_code}")
            data = response.json()
            print(f"   Count: {data.get('count', 0)}")
            print(f"   Incidents: {len(data.get('incidents', []))}")
        except httpx.TimeoutException:
            print("   ERROR: Request timed out after 10 seconds")
        except Exception as e:
            print(f"   ERROR: {e}")
        
        # Test 4: WebSocket (just check if endpoint exists)
        print("\n[4] WebSocket endpoint exists at /ws")
        print("   (Cannot test WebSocket with HTTP client)")
        
        print("\n" + "=" * 60)
        print("Test Complete")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_endpoints())

