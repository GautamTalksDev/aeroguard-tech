"""
Check if the API can start without errors
"""
import sys
import traceback

print("=" * 60)
print("Checking API Startup...")
print("=" * 60)

try:
    print("\n[1] Importing main module...")
    import main
    print("   [OK] Main module imported successfully")
    
    print("\n[2] Checking app instance...")
    app = main.app
    print(f"   [OK] App created: {app.title}")
    
    print("\n[3] Checking routers...")
    routes = [r.path for r in app.routes]
    print(f"   [OK] Found {len(routes)} routes")
    print(f"   Sample routes: {routes[:5]}")
    
    print("\n[4] Checking services...")
    print(f"   [OK] MongoDB service: {'mock' if main.mongodb_service.use_mock else 'real'}")
    print(f"   [OK] Gemini service: {'mock' if main.gemini_service.use_mock else 'real'}")
    print(f"   [OK] Solana service: {'mock' if main.solana_service.use_mock else 'real'}")
    
    print("\n" + "=" * 60)
    print("[OK] All checks passed! API should start successfully.")
    print("=" * 60)
    print("\nTo start the server, run:")
    print("  npm run dev:api")
    print("  OR")
    print("  python -m uvicorn main:app --reload --port 8000")
    
except Exception as e:
    print(f"\n[ERROR] {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)

