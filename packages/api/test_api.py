"""
Quick API Test Script
Tests the incidents endpoint to diagnose issues
"""
import asyncio
import httpx
import sys

API_BASE = "http://localhost:8000"

async def test_api():
    """Test API endpoints"""
    async with httpx.AsyncClient(timeout=10.0) as client:
        print("=" * 60)
        print("Testing API Endpoints")
        print("=" * 60)
        
        # Test health
        try:
            response = await client.get(f"{API_BASE}/api/v1/health")
            print(f"[OK] /api/v1/health: {response.status_code} - {response.json()}")
        except Exception as e:
            print(f"[FAIL] /api/v1/health failed: {e}")
            return False
        
        # Test incidents endpoint
        try:
            response = await client.get(f"{API_BASE}/api/v1/incidents/?limit=10&sort_by=priority_score&order=desc")
            print(f"\n[OK] GET /api/v1/incidents/: {response.status_code}")
            data = response.json()
            print(f"  Response: {len(data.get('incidents', []))} incidents")
            print(f"  Count: {data.get('count', 0)}")
            if response.status_code != 200:
                print(f"  Error: {data}")
                return False
        except httpx.ConnectError:
            print(f"\n[FAIL] Cannot connect to {API_BASE}")
            print("  Make sure the API server is running:")
            print("  cd packages/api && python -m uvicorn main:app --host 0.0.0.0 --port 8000")
            return False
        except httpx.HTTPStatusError as e:
            print(f"\n[FAIL] GET /api/v1/incidents/ failed: HTTP {e.response.status_code}")
            print(f"  Error: {e.response.text[:500]}")
            return False
        except Exception as e:
            print(f"\n[FAIL] GET /api/v1/incidents/ failed: {type(e).__name__}: {e}")
            import traceback
            print(f"  Traceback: {traceback.format_exc()[:500]}")
            return False
        
        print("\n" + "=" * 60)
        print("[OK] All tests passed!")
        print("=" * 60)
        return True

if __name__ == "__main__":
    success = asyncio.run(test_api())
    sys.exit(0 if success else 1)
