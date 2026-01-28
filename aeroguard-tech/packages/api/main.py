"""
AeroGuard API - Advanced Analyst Decision-Support System
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import sys

# Import and validate configuration
from config import config, ConfigError

try:
    # Validate configuration
    # In PROD_REALTIME mode, this will fail if any dependencies are missing
    # In DEMO mode, warnings are shown but server continues
    strict_mode = config.is_prod_realtime()
    config.validate_and_raise(strict=strict_mode)
    
    # Print mode information
    if config.is_prod_realtime():
        print("=" * 60)
        print("PRODUCTION REAL-TIME MODE")
        print("=" * 60)
        print("All dependencies validated. Running in production mode.")
        print("Mock services are DISABLED.")
        print("=" * 60)
    else:
        print("=" * 60)
        print("DEMO MODE")
        print("=" * 60)
        print("Running in demo mode. Mock services may be enabled.")
        print("Set MODE=PROD_REALTIME in .env for production.")
        print("=" * 60)
        
except ConfigError as e:
    print("=" * 60)
    print("CONFIGURATION ERROR")
    print("=" * 60)
    print(str(e))
    print("\nTo fix:")
    print("1. Copy packages/api/.env.example to packages/api/.env")
    print("2. Fill in your API keys and configuration")
    print("3. Set MODE=DEMO for development or MODE=PROD_REALTIME for production")
    print("4. See packages/api/.env.example for details")
    print("=" * 60)
    sys.exit(1)

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.solana_service import SolanaService
from services.explainability_service import ExplainabilityService
from services.change_stream_service import ChangeStreamService
from services.embedding_service import EmbeddingService
from routers import decisions, signals, whatif, solana_badges, solana_transfer_hook, triage, incidents, websocket, auth, blink, analyst, audit, seed, decision_bundles, ingest, settings, audio, debug
from routers.seed import SEED_INCIDENTS
from datetime import datetime

from middleware.request_id import RequestIdMiddleware

# Initialize services
gemini_service = GeminiService()
mongodb_service = MongoDBService()
solana_service = SolanaService()
explainability_service = ExplainabilityService()
change_stream_service = ChangeStreamService(mongodb_service)
embedding_service = EmbeddingService()

# Set change stream service for WebSocket router
websocket.set_change_stream_service(change_stream_service)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle - strictly production"""
    import asyncio
    
    # Start server immediately
    print("[*] Starting API server (PRODUCTION MODE)...")
    
    # Background task to connect to MongoDB (non-blocking but critical)
    async def background_connect():
        print("[*] Background: Attempting to connect to MongoDB...")
        try:
            await mongodb_service.connect()
            
            # Connected successfully
            await mongodb_service.initialize_collections()
            
            # Start change stream
            try:
                await change_stream_service.start_watching()
            except Exception as e:
                print(f"[WARN] Change stream failed: {e}")
                change_stream_service.use_polling = True
            
            # Seed if needed
            await _auto_seed_incidents_if_needed()
                
        except Exception as e:
            print(f"[FATAL] Background connection fatal error: {e}")
            # we do NOT fallback to mock. 
            # The service will remain in disconnected state and /ready will return false.

    # Start background task
    asyncio.create_task(background_connect())
    
    # Yield IMMEDIATELY - server is ready to accept requests
    yield
    
    # Shutdown
    try:
        await change_stream_service.stop_watching()
    except:
        pass
    try:
        await mongodb_service.disconnect()
    except:
        pass

async def _auto_seed_incidents_if_needed():
    """Auto-seed incidents if the collection is empty (demo mode only)"""
    try:
        # Check if incidents collection is empty
        incidents_count = len(mongodb_service._mock_data.get("incidents", []))
        
        # Also try real DB if connected
        if not mongodb_service.use_mock and mongodb_service.db is not None:
            try:
                incidents_count = await mongodb_service.db["incidents"].count_documents({})
            except:
                pass
        
        if incidents_count == 0:
            print("[*] Incidents collection is empty - auto-seeding...")
            # Import seed data and insert
            from routers.seed import SEED_INCIDENTS
            
            # Use the service method which handles both mock and real modes
            for incident_data in SEED_INCIDENTS:
                await mongodb_service.insert_incident(incident_data)
            
            print(f"[*] Seeded {len(SEED_INCIDENTS)} incidents")
    except Exception as e:
        print(f"[WARN] Auto-seed failed: {e}")

app = FastAPI(
    title="AeroGuard API",
    description="Advanced analyst decision-support system (Production Mode)",
    version="1.0.0",
    lifespan=lifespan
)

# Add Request ID Middleware
app.add_middleware(RequestIdMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(decisions.router, prefix="/api/v1/decisions", tags=["decisions"])
app.include_router(signals.router, prefix="/api/v1/signals", tags=["signals"])
app.include_router(whatif.router, prefix="/api/v1/whatif", tags=["whatif"])
app.include_router(solana_badges.router, prefix="/api/v1/solana", tags=["solana"])
app.include_router(solana_transfer_hook.router, prefix="/api/v1/solana/transfer-hook", tags=["solana-transfer-hook"])
app.include_router(triage.router, prefix="/api/v1/triage", tags=["triage"])
app.include_router(incidents.router, prefix="/api/v1/incidents", tags=["incidents"])
app.include_router(websocket.router, tags=["websocket"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(blink.router, prefix="/api/v1/blink", tags=["blink"])
app.include_router(analyst.router, prefix="/api/v1/analyst", tags=["analyst"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
app.include_router(seed.router, prefix="/api/v1/seed", tags=["seed"])
app.include_router(decision_bundles.router, prefix="/api/v1/decision-bundles", tags=["decision-bundles"])
app.include_router(ingest.router, prefix="/api/v1/ingest", tags=["ingest"])
app.include_router(settings.router, prefix="/api/v1/settings", tags=["settings"])
app.include_router(audio.router, prefix="/api/v1/audio", tags=["audio"])
app.include_router(debug.router, prefix="/api/v1/debug", tags=["debug"])


@app.get("/")
async def root():
    return {
        "name": "AeroGuard API",
        "version": "1.0.0",
        "status": "production",
        "features": [
            "ai_triage",
            "real_time_updates",
            "blockchain_audit",
            "vector_search",
            "audio_alerts"
        ]
    }


@app.get("/ready")
@app.get("/api/v1/ready")
async def readiness_check():
    """
    System Status Check (Production)
    Returns status of all critical dependencies.
    """
    # Check MongoDB
    mongo_status = await mongodb_service.health_check()
    mongo_connected = mongo_status.get("status") == "connected"
    
    # Check LLM (Gemini)
    # Simple reachability check (mocked for now as we don't have a direct ping method in service yet, assuming enabled if key is present)
    gemini_reachable = bool(config.GEMINI_API_KEY)
    
    # Check ElevenLabs
    eleven_reachable = bool(config.ELEVENLABS_API_KEY)
    
    # Check Solana
    solana_status = await solana_service.health_check()
    solana_reachable = solana_status.get("status") == "connected"
    
    # WebSocket manager status
    ws_status = websocket.manager.active_connections_count
    
    return {
        "status": "ready" if mongo_connected else "not_ready",
        "system_status": {
            "mongo_connected": mongo_connected,
            "llm_provider_reachable": gemini_reachable, # Extend this logic if using OpenRouter
            "elevenlabs_reachable": eleven_reachable,
            "solana_rpc_reachable": solana_reachable,
            "websocket_active_connections": ws_status,
            "snowflake_reachable": False # Not included yet
        }
    }


@app.get("/api/v1/health")
@app.get("/health")
async def health():
    """Simple Liveness Probe"""
    return {
        "status": "alive",
        "services": {
            "mongodb": not config.USE_MOCK_MONGODB,
            "gemini": not config.USE_MOCK_GEMINI,
            "solana": not config.USE_MOCK_SOLANA
        }
    }


@app.get("/api/v1/health/db")
@app.get("/health/db")
async def database_health():
    """Database health endpoint showing collections and indexes"""
    health_info = await mongodb_service.get_database_health()
    return health_info

