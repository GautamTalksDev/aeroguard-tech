"""
Health and readiness endpoints
"""
from fastapi import APIRouter
from datetime import datetime, timezone
from core.config import config
import asyncio

router = APIRouter()

@router.get("/health")
async def health():
    """
    Liveness probe - returns instantly, no dependencies
    """
    return {
        "ok": True,
        "mode": config.MODE.value,
        "ts": datetime.now(timezone.utc).isoformat(),
        "version": config.VERSION
    }

@router.get("/ready")
async def ready():
    """
    Readiness probe - checks dependencies with strict timeouts
    Returns ready status and dependency health
    """
    deps = {}
    
    # Check MongoDB
    mongo_ready = False
    if config.should_use_real_mongo():
        try:
            from services.mongodb_service import get_mongodb_service
            service = get_mongodb_service()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            mongo_ready = status.get("status") == "connected"
        except Exception:
            mongo_ready = False
    else:
        mongo_ready = True  # Mock mode, always ready
    
    deps["mongo"] = {
        "ready": mongo_ready,
        "mode": "real" if config.should_use_real_mongo() else "mocked"
    }
    
    # Check LLM
    llm_ready = False
    if config.should_use_real_llm():
        try:
            from services.gemini_service import GeminiService
            service = GeminiService()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            llm_ready = status.get("available", False)
        except Exception:
            llm_ready = False
    else:
        llm_ready = True  # Mock mode
    
    deps["llm"] = {
        "ready": llm_ready,
        "mode": "real" if config.should_use_real_llm() else "mocked"
    }
    
    # Check Solana
    solana_ready = False
    if config.should_use_real_solana():
        try:
            from services.solana_service import SolanaService
            service = SolanaService()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            solana_ready = status.get("status") == "connected"
        except Exception:
            solana_ready = False
    else:
        solana_ready = True  # Mock mode
    
    deps["solana"] = {
        "ready": solana_ready,
        "mode": "real" if config.should_use_real_solana() else "mocked"
    }
    
    # Check ElevenLabs
    elevenlabs_ready = False
    if config.should_use_real_elevenlabs():
        try:
            # ElevenLabs service check would go here
            elevenlabs_ready = False  # Placeholder
        except Exception:
            elevenlabs_ready = False
    else:
        elevenlabs_ready = True  # Mock mode
    
    deps["elevenlabs"] = {
        "ready": elevenlabs_ready,
        "mode": "real" if config.should_use_real_elevenlabs() else "mocked"
    }
    
    # Overall ready status
    all_ready = all(dep["ready"] for dep in deps.values())
    
    return {
        "ready": all_ready,
        "deps": deps,
        "ts": datetime.now(timezone.utc).isoformat()
    }
