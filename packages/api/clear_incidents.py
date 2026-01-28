"""
Clear all incidents and signals to start fresh
Use this before ingesting CSV datasets
"""
import asyncio
import httpx
import sys

API_BASE = "http://localhost:8000/api/v1"

async def clear_all_incidents():
    """Clear all incidents from the system"""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            # Check if API is running
            response = await client.get(f"{API_BASE}/health")
            response.raise_for_status()
            print("[OK] API is running")
        except Exception as e:
            print(f"[ERROR] API is not running: {e}")
            print("   Please start the API server first:")
            print("   cd packages/api && python -m uvicorn main:app --reload --port 8000")
            return False
        
        # Get all incidents
        print("\n[INFO] Fetching all incidents...")
        try:
            response = await client.get(f"{API_BASE}/incidents/?limit=1000")
            response.raise_for_status()
            incidents_data = response.json()
            incidents = incidents_data.get("incidents", [])
            print(f"   Found {len(incidents)} incidents")
            
            if len(incidents) == 0:
                print("[INFO] No incidents to clear")
                return True
            
            # Note: There's no delete endpoint, so we'll just inform the user
            # In mock mode, incidents will be cleared on restart
            # In real DB mode, they would need manual deletion
            print(f"\n[INFO] To clear incidents:")
            print("   1. Stop the API server")
            print("   2. Restart it (mock mode will start fresh)")
            print("   3. Or run the CSV ingestion script to add new incidents")
            print("\n[INFO] The CSV ingestion will create NEW incidents from your CSV files")
            print("   The existing 3 seeded incidents will remain, but you'll see many more!")
            
            return True
        except Exception as e:
            print(f"[ERROR] Failed to fetch incidents: {e}")
            return False

if __name__ == "__main__":
    print("=" * 80)
    print("Clear Incidents Script")
    print("=" * 80)
    print("\nNote: This script checks existing incidents.")
    print("To start fresh with CSV data, run: python ingest_csv_datasets.py")
    print("=" * 80)
    print()
    
    try:
        success = asyncio.run(clear_all_incidents())
        if success:
            print("\n✅ Check complete!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
