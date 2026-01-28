"""
AeroGuard API - Advanced Analyst Decision-Support System
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import sys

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

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.solana_service import SolanaService
from services.explainability_service import ExplainabilityService
from services.change_stream_service import ChangeStreamService
from services.embedding_service import EmbeddingService
from services.audio_generation_service import AudioGenerationService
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
audio_generation_service = AudioGenerationService(mongodb_service, change_stream_service)

# Set change stream service for WebSocket router
websocket.set_change_stream_service(change_stream_service)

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
    description="Advanced analyst decision-support system (Production Mode)",
    version="1.0.0",
    lifespan=lifespan
)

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
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers - Health and metrics first
from routers import health, metrics as metrics_router
app.include_router(health.router, tags=["health"])
app.include_router(health.router, prefix="/api/v1", tags=["health"])  # Also expose at /api/v1/health
app.include_router(metrics_router.router, prefix="/api/v1", tags=["metrics"])

# Include other routers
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

