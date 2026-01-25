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
    # Validate configuration (non-strict mode - warnings only)
    config.validate_and_raise(strict=False)
except ConfigError as e:
    print("=" * 60)
    print("CONFIGURATION ERROR")
    print("=" * 60)
    print(str(e))
    print("\nTo fix:")
    print("1. Copy packages/api/.env.example to packages/api/.env")
    print("2. Fill in your API keys and configuration")
    print("3. See packages/api/.env.example for details")
    print("=" * 60)
    # Don't exit in non-strict mode, just warn
    # sys.exit(1)

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.solana_service import SolanaService
from services.explainability_service import ExplainabilityService
from services.change_stream_service import ChangeStreamService
from services.embedding_service import EmbeddingService
from routers import decisions, signals, whatif, solana_badges, solana_transfer_hook, triage, incidents, websocket, auth, blink, analyst, audit, seed, decision_bundles, ingest
from routers.seed import SEED_INCIDENTS
from datetime import datetime

# Initialize services
gemini_service = GeminiService()
mongodb_service = MongoDBService()
solana_service = SolanaService()
explainability_service = ExplainabilityService()
change_stream_service = ChangeStreamService(mongodb_service)
embedding_service = EmbeddingService()

# Set change stream service for WebSocket router
websocket.set_change_stream_service(change_stream_service)


async def _auto_seed_incidents_if_needed():
    """Auto-seed incidents if incidents list is empty (works in both mock and real MongoDB)"""
    # Check if incidents exist
    if mongodb_service.use_mock:
        incidents = mongodb_service._mock_data.get("incidents", [])
        if len(incidents) > 0:
            return  # Already has incidents, don't seed
    else:
        # Check real MongoDB
        if mongodb_service.db is None:
            # DB not available, use mock mode for seeding
            mongodb_service.use_mock = True
        else:
            try:
                import asyncio
                collection = mongodb_service.db["incidents"]
                count = await asyncio.wait_for(
                    collection.count_documents({}),
                    timeout=2.0
                )
                if count > 0:
                    print(f"Found {count} existing incidents in MongoDB, skipping seed")
                    return
            except Exception as e:
                print(f"Error checking MongoDB for existing incidents: {e}")
                # Fall back to mock mode for seeding
                mongodb_service.use_mock = True
    
    print("Auto-seeding incidents...")
    try:
        seeded_count = 0
        for incident_data in SEED_INCIDENTS:
            incident_id = incident_data["incident_id"]
            
            # Check if incident already exists (skip if it does)
            if not mongodb_service.use_mock and mongodb_service.db is not None:
                try:
                    import asyncio
                    collection = mongodb_service.db["incidents"]
                    existing = await asyncio.wait_for(
                        collection.find_one({"incident_id": incident_id}),
                        timeout=1.0
                    )
                    if existing:
                        print(f"Incident {incident_id} already exists, skipping")
                        continue
                except Exception:
                    pass  # Continue to insert if check fails
            
            signals = incident_data["signals"]
            
            # Insert signals
            signal_ids = []
            for signal in signals:
                try:
                    signal_id = await mongodb_service.insert_signal(signal)
                    signal_ids.append(signal_id)
                except Exception as e:
                    print(f"Failed to insert signal {signal['signal_id']}: {e}")
            
            # Create incident
            incident = {
                "incident_id": incident_id,
                "title": incident_data["title"],
                "description": incident_data["description"],
                "priority_score": incident_data["priority_score"],
                "conflict_score": incident_data["conflict_score"],
                "confidence": incident_data["confidence"],
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "status": "new",
                "severity": incident_data.get("severity", "medium"),
                "signals": signal_ids,
                "missing_evidence": incident_data.get("missing_evidence", [])
            }
            
            # Generate embedding
            hypotheses_text = f"Incident: {incident_data['title']}. Description: {incident_data['description']}. Signals: {', '.join([s['signal_id'] for s in signals[:5]])}"
            embedding = await embedding_service.generate_embedding(hypotheses_text)
            
            incident["embedding"] = embedding
            incident["embedding_text"] = hypotheses_text
            
            # Insert incident
            try:
                await mongodb_service.insert_incident(incident)
                seeded_count += 1
                print(f"✓ Seeded incident: {incident_id}")
            except Exception as e:
                print(f"Failed to insert incident {incident_id}: {e}")
        
        print(f"Auto-seeded {seeded_count} incidents")
    except Exception as e:
        print(f"Error during auto-seeding: {e}")
        import traceback
        traceback.print_exc()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle - fast startup, background initialization"""
    import asyncio
    
    # Start server immediately - don't wait for anything
    print("[*] Starting API server...")
    
    # Set mock mode immediately (no await - instant)
    mongo_uri = config.MONGODB_URI
    use_mock_env = config.USE_MOCK_MONGODB
    
    # Set mock mode immediately so server can start accepting requests
    mongodb_service.use_mock = True
    change_stream_service.use_polling = True
    change_stream_service.watching = True
    
    # Also set mongo_connection to mock mode to keep both systems in sync
    from src.db.mongo import mongo_connection
    mongo_connection.use_mock = True
    
    print(f"[OK] API server ready (MongoDB: MOCK, initializing in background...)")
    
    # Background task to initialize collections (non-blocking)
    async def background_init():
        try:
            await asyncio.wait_for(
                mongodb_service.initialize_collections(),
                timeout=2.0
            )
        except Exception as e:
            print(f"[WARN] Background init error: {type(e).__name__}")
    
    # Background task to connect to MongoDB (non-blocking)
    async def background_mongo_connect():
        if use_mock_env or not mongo_uri:
            return  # Already in mock mode
        
        try:
            print("[*] Background: Connecting to MongoDB Atlas...")
            await asyncio.wait_for(
                mongodb_service.connect(),
                timeout=10.0
            )
            
            # Verify db is actually set before switching modes
            if mongodb_service.db is not None:
                mongodb_service.use_mock = False
                print("[OK] Background: MongoDB connected, switching to real mode")
                
                # Initialize collections
                try:
                    await asyncio.wait_for(
                        mongodb_service.initialize_collections(),
                        timeout=5.0
                    )
                except Exception as e:
                    print(f"[WARN] Background: Collection init error: {type(e).__name__}")
                    mongodb_service.use_mock = True
                
                # Start change stream only if we're in real mode
                if not mongodb_service.use_mock:
                    try:
                        await asyncio.wait_for(
                            change_stream_service.start_watching(),
                            timeout=2.0
                        )
                    except Exception as e:
                        print(f"[WARN] Background: Change stream error: {type(e).__name__}")
                        change_stream_service.use_polling = True
            else:
                print("[WARN] Background: MongoDB connection succeeded but db is None, staying in mock mode")
        except asyncio.TimeoutError:
            print("[WARN] Background: MongoDB connection timeout, staying in mock mode")
        except Exception as e:
            print(f"[WARN] Background: MongoDB connection failed: {type(e).__name__}: {str(e)[:100]}")
    
    # Start all background tasks (non-blocking)
    asyncio.create_task(background_init())
    asyncio.create_task(background_mongo_connect())
    
    # Start seeding in background (don't block server startup)
    async def background_seed():
        try:
            await asyncio.wait_for(
                _auto_seed_incidents_if_needed(),
                timeout=15.0
            )
        except:
            print("[WARN] Background seeding timed out or failed")
    
    asyncio.create_task(background_seed())
    
    # Yield IMMEDIATELY - server is ready to accept requests NOW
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


app = FastAPI(
    title="AeroGuard API",
    description="Advanced analyst decision-support system",
    version="1.0.0",
    lifespan=lifespan
)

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


@app.get("/")
async def root():
    return {
        "name": "AeroGuard API",
        "version": "1.0.0",
        "status": "operational",
        "features": {
            "gemini": "enabled" if not gemini_service.use_mock else "mock",
            "mongodb": "enabled" if not mongodb_service.use_mock else "mock",
            "solana": "enabled" if not solana_service.use_mock else "mock"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint - responds immediately, doesn't wait for slow services"""
    # Return immediately with current status, don't wait for health checks
    # This ensures the endpoint never hangs
    return {
        "status": "healthy",
        "api": "operational",
        "mongodb_mode": "mock" if mongodb_service.use_mock else "real",
        "services": {
            "gemini": {"status": "enabled" if not gemini_service.use_mock else "mock", "available": True},
            "mongodb": {"status": "mock" if mongodb_service.use_mock else "connected", "available": True},
            "solana": {"status": "enabled" if not solana_service.use_mock else "mock", "available": True}
        }
    }


@app.get("/health/db")
async def database_health():
    """Database health endpoint showing collections and indexes"""
    health_info = await mongodb_service.get_database_health()
    return health_info

