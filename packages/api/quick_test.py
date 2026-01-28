"""Quick test to verify server can start and respond"""
import asyncio
import httpx
import subprocess
import time
import sys

async def test_health():
    """Test if health endpoint responds quickly"""
    print("Testing /health endpoint...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            start = time.time()
            response = await client.get("http://localhost:8000/health")
            elapsed = time.time() - start
            print(f"✓ Health endpoint responded in {elapsed:.2f}s")
            print(f"  Status: {response.status_code}")
            print(f"  Response: {response.json()}")
            return True
    except httpx.TimeoutException:
        print("✗ Health endpoint timed out (>5s)")
        return False
    except httpx.ConnectError:
        print("✗ Could not connect - is server running?")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Quick Server Test")
    print("=" * 60)
    print("\nMake sure the server is running:")
    print("  npm run dev:api")
    print("\nWaiting 2 seconds for server to be ready...")
    time.sleep(2)
    print()
    
    success = asyncio.run(test_health())
    sys.exit(0 if success else 1)

