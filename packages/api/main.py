"""
AeroGuard API - Advanced Analyst Decision-Support System
"""
<<<<<<< HEAD
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
=======
from fastapi import FastAPI, HTTPException, BackgroundTasks
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import sys

<<<<<<< HEAD
# Import new config system
from core.config import config
from core.logging import logger
from core.metrics import metrics

# Validate configuration (non-blocking - log errors but continue)
errors = config.validate_prod()
if errors and config.is_real_mode():
    logger.warning("Configuration validation errors", errors=errors)
    # In REAL mode, log but don't exit - let /ready endpoint report issues
elif errors:
    logger.info("Configuration warnings (non-blocking)", errors=errors)

# Print startup banner
config.print_startup_banner()
=======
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
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.solana_service import SolanaService
from services.explainability_service import ExplainabilityService
from services.change_stream_service import ChangeStreamService
from services.embedding_service import EmbeddingService
<<<<<<< HEAD
from services.audio_generation_service import AudioGenerationService
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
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
<<<<<<< HEAD
audio_generation_service = AudioGenerationService(mongodb_service, change_stream_service)
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

# Set change stream service for WebSocket router
websocket.set_change_stream_service(change_stream_service)

<<<<<<< HEAD
# Set embedding service for incidents router
incidents.set_embedding_service(embedding_service)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Non-blocking startup - server starts immediately"""
    import asyncio
    from datetime import datetime, timezone
    
    # Initialize services (non-blocking constructors)
    services_initialized = {
        "mongodb": False,
        "gemini": False,
        "solana": False,
        "change_stream": False
    }
    
    async def initialize_services():
        """Initialize all services in background"""
        # MongoDB connection with timeout
        if config.should_use_real_mongo():
            try:
                await asyncio.wait_for(
                    mongodb_service.connect(),
                    timeout=5.0
                )
                await mongodb_service.initialize_collections()
                services_initialized["mongodb"] = True
                metrics.set_mongo_last_connection(datetime.now(timezone.utc))
                logger.info("MongoDB: connected")
            except Exception as e:
                logger.warning(f"MongoDB: fallback to mock ({str(e)[:50]})")
                mongodb_service.use_mock = True
                await mongodb_service.initialize_collections()
        else:
            mongodb_service.use_mock = True
            await mongodb_service.initialize_collections()
            logger.info("MongoDB: mocked")
        
        # Initialize change stream service
        if config.should_use_real_mongo() and mongodb_service.db:
            try:
                await asyncio.wait_for(
                    change_stream_service.start_watching(),
                    timeout=5.0
                )
                services_initialized["change_stream"] = True
                logger.info("Change stream: started")
            except Exception as e:
                logger.warning(f"Change stream: using polling ({str(e)[:50]})")
                change_stream_service.use_polling = True
        
        # Start WebSocket broadcast processor
        try:
            websocket.manager.start_broadcast_processor()
            logger.info("WebSocket: broadcast processor started")
        except Exception as e:
            logger.warning(f"WebSocket: failed to start broadcast processor ({str(e)[:50]})")
        
        # Start continuous audio generation service
        try:
            await audio_generation_service.start()
            logger.info("Audio generation: continuous service started")
        except Exception as e:
            logger.warning(f"Audio generation: failed to start continuous service ({str(e)[:50]})")
        
        # Seed incidents if in mock mode AND no incidents exist
        if mongodb_service.use_mock:
            try:
                from core.repositories.factory import get_incident_repository
                repo = get_incident_repository(mongodb_service)
                
                # Check if incidents already exist
                incidents_list, count = await repo.list(limit=1, skip=0)
                if count == 0:
                    # Only seed if no incidents exist
                    from routers.seed import SEED_INCIDENTS
                    incidents_to_seed = []
                    for seed_data in SEED_INCIDENTS[:3]:  # Seed first 3
                        incidents_to_seed.append({
                            "incident_id": seed_data["incident_id"],
                            "title": seed_data["title"],
                            "description": seed_data["description"],
                            "priority_score": seed_data["priority_score"],
                            "conflict_score": seed_data.get("conflict_score", 0),
                            "confidence": seed_data.get("confidence", 0.7),
                            "status": "open",
                            "severity": "high" if seed_data["priority_score"] > 70 else "medium"
                        })
                    repo.seed(incidents_to_seed)
                    logger.info(f"Seeded {len(incidents_to_seed)} incidents (no existing incidents found)")
                else:
                    logger.info(f"Skipping seed - {count} incidents already exist")
            except Exception as e:
                logger.warning(f"Failed to seed incidents: {e}")
    
    # Start initialization task (non-blocking)
    init_task = asyncio.create_task(initialize_services())
    
    # Store task reference for monitoring
    app.state.init_task = init_task
    
    # Yield immediately - server ready
    yield
    
    # Shutdown
    if not init_task.done():
        init_task.cancel()
        try:
            await init_task
        except asyncio.CancelledError:
            pass
    
    try:
        await audio_generation_service.stop()
    except:
        pass
=======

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
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    try:
        await change_stream_service.stop_watching()
    except:
        pass
    try:
        await mongodb_service.disconnect()
    except:
        pass

<<<<<<< HEAD
=======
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
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

app = FastAPI(
    title="AeroGuard API",
    description="Advanced analyst decision-support system (Production Mode)",
    version="1.0.0",
    lifespan=lifespan
)

<<<<<<< HEAD
# Add Request ID Middleware (first - adds request_id to all requests)
app.add_middleware(RequestIdMiddleware)

# Add API Key Middleware (before CORS)
from middleware.auth import APIKeyMiddleware
app.add_middleware(APIKeyMiddleware)

# CORS Options Middleware (before CORS to handle OPTIONS quickly)
from middleware.cors_options import CORSOptionsMiddleware
app.add_middleware(CORSOptionsMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins_list,
=======
# Add Request ID Middleware
app.add_middleware(RequestIdMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

<<<<<<< HEAD
# Include routers - Health and metrics first
from routers import health, metrics as metrics_router
app.include_router(health.router, tags=["health"])
app.include_router(health.router, prefix="/api/v1", tags=["health"])  # Also expose at /api/v1/health
app.include_router(metrics_router.router, prefix="/api/v1", tags=["metrics"])

# Include other routers
=======
# Include routers
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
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
<<<<<<< HEAD
        "version": config.VERSION,
        "mode": config.MODE.value,
        "status": "running",
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with request_id"""
    request_id = getattr(request.state, "request_id", "unknown")
    
    logger.error(
        message=str(exc),
        request_id=request_id,
        path=request.url.path,
        method=request.method,
        error_type=type(exc).__name__
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_ERROR",
            "message": "An internal error occurred",
            "request_id": request_id
        }
    )
=======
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
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

