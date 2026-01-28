"""
Settings API Endpoints - Configuration and Connectivity Tests
"""
import os
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
<<<<<<< HEAD
from core.config import config

router = APIRouter()

# Use shared service instances from main.py
# Import them lazily to avoid circular dependencies
def get_mongodb_service():
    from routers.incidents import get_mongodb_service as get_incidents_mongo
    return get_incidents_mongo()

def get_gemini_service():
    from services.gemini_service import GeminiService
    # Return singleton instance if available, otherwise create new
    if not hasattr(get_gemini_service, '_instance'):
        get_gemini_service._instance = GeminiService()
    return get_gemini_service._instance

def get_solana_service():
    from services.solana_service import SolanaService
    if not hasattr(get_solana_service, '_instance'):
        get_solana_service._instance = SolanaService()
    return get_solana_service._instance
=======
from services.mongodb_service import MongoDBService
from services.gemini_service import GeminiService
from services.solana_service import SolanaService

router = APIRouter()

mongodb_service = MongoDBService()
gemini_service = GeminiService()
solana_service = SolanaService()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


@router.get("/config")
async def get_config():
    """
    Get current configuration (non-secret values only)
    """
<<<<<<< HEAD
    mongodb_service = get_mongodb_service()
    gemini_service = get_gemini_service()
    solana_service = get_solana_service()
    
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    return {
        "environment": os.getenv("ENVIRONMENT", "development"),
        "version": "1.0.0",
        "services": {
            "mongodb": {
<<<<<<< HEAD
                "enabled": not mongodb_service.use_mock and mongodb_service.db is not None,
=======
                "enabled": not mongodb_service.use_mock,
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "database": mongodb_service.db_name if mongodb_service.db_name else "aeroguard"
            },
            "gemini": {
                "enabled": not gemini_service.use_mock,
<<<<<<< HEAD
                "model": gemini_service.model_name if hasattr(gemini_service, 'model_name') else "gemini-1.5-flash"
            },
            "openrouter": {
                "enabled": config.should_use_real_llm() and os.getenv("OPENROUTER_API_KEY") is not None,
                "model": config.OPENROUTER_MODEL
            },
            "elevenlabs": {
                "enabled": config.should_use_real_elevenlabs()
            },
            "solana": {
                "enabled": not solana_service.use_mock,
                "network": config.SOLANA_NETWORK
=======
                "model": gemini_service.model_name if gemini_service.model_name else "gemini-pro"
            },
            "openrouter": {
                "enabled": os.getenv("OPENROUTER_API_KEY") is not None and os.getenv("USE_MOCK_OPENROUTER", "true").lower() != "true",
                "model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
            },
            "elevenlabs": {
                "enabled": os.getenv("ELEVENLABS_API_KEY") is not None and os.getenv("USE_MOCK_ELEVENLABS", "true").lower() != "true"
            },
            "solana": {
                "enabled": not solana_service.use_mock,
                "network": os.getenv("SOLANA_NETWORK", "devnet")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            },
            "snowflake": {
                "enabled": False  # Not implemented yet
            }
        },
        "features": {
<<<<<<< HEAD
            "real_embeddings": config.USE_REAL_EMBEDDINGS,
=======
            "real_embeddings": os.getenv("USE_REAL_EMBEDDINGS", "false").lower() == "true",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "websocket": True  # Always enabled
        }
    }


@router.post("/test/{service}")
async def test_service(service: str):
    """
    Test connectivity for a specific service
    """
    if service == "mongodb":
        return await test_mongodb()
    elif service == "gemini":
        return await test_gemini()
    elif service == "openrouter":
        return await test_openrouter()
    elif service == "elevenlabs":
        return await test_elevenlabs()
    elif service == "solana":
        return await test_solana()
    elif service == "websocket":
        return await test_websocket()
    else:
        raise HTTPException(status_code=404, detail=f"Unknown service: {service}")


async def test_mongodb() -> Dict[str, Any]:
    """Test MongoDB connectivity"""
    try:
<<<<<<< HEAD
        mongodb_service = get_mongodb_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        health = await mongodb_service.health_check()
        if health.get("status") == "connected":
            return {
                "service": "mongodb",
                "status": "pass",
                "message": "MongoDB connection successful",
                "details": {
                    "database": mongodb_service.db_name,
                    "mock_mode": mongodb_service.use_mock
                }
            }
        else:
            return {
                "service": "mongodb",
                "status": "fail",
                "message": health.get("error", "Connection failed"),
                "details": {"mock_mode": mongodb_service.use_mock}
            }
    except Exception as e:
<<<<<<< HEAD
        mongodb_service = get_mongodb_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "service": "mongodb",
            "status": "fail",
            "message": str(e),
<<<<<<< HEAD
            "details": {"mock_mode": mongodb_service.use_mock if mongodb_service else True}
=======
            "details": {"mock_mode": mongodb_service.use_mock}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }


async def test_gemini() -> Dict[str, Any]:
    """Test Gemini AI connectivity"""
    try:
<<<<<<< HEAD
        gemini_service = get_gemini_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        health = await gemini_service.health_check()
        if health.get("status") == "connected":
            return {
                "service": "gemini",
                "status": "pass",
                "message": "Gemini AI connection successful",
                "details": {
<<<<<<< HEAD
                    "model": gemini_service.model_name if hasattr(gemini_service, 'model_name') else "gemini-1.5-flash",
=======
                    "model": gemini_service.model_name,
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    "mock_mode": gemini_service.use_mock
                }
            }
        else:
            return {
                "service": "gemini",
                "status": "fail",
                "message": health.get("error", "Connection failed"),
                "details": {"mock_mode": gemini_service.use_mock}
            }
    except Exception as e:
<<<<<<< HEAD
        gemini_service = get_gemini_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "service": "gemini",
            "status": "fail",
            "message": str(e),
<<<<<<< HEAD
            "details": {"mock_mode": gemini_service.use_mock if gemini_service else True}
=======
            "details": {"mock_mode": gemini_service.use_mock}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }


async def test_openrouter() -> Dict[str, Any]:
    """Test OpenRouter connectivity"""
    try:
        # Import AI Orchestrator which handles OpenRouter
        from services.ai_orchestrator_service import AIOrchestratorService
        orchestrator = AIOrchestratorService()
        
        # Simple test call
        result = await orchestrator.text_analysis(
            prompt="Test connection. Reply with 'OK'.",
            context={},
            system_prompt="You are a test assistant. Reply with exactly 'OK'."
        )
        
        if result and "result" in result:
            return {
                "service": "openrouter",
                "status": "pass",
                "message": "OpenRouter connection successful",
                "details": {
                    "model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"),
                    "response_received": True
                }
            }
        else:
            return {
                "service": "openrouter",
                "status": "fail",
                "message": "No response from OpenRouter",
                "details": {}
            }
    except Exception as e:
        return {
            "service": "openrouter",
            "status": "fail",
            "message": str(e),
            "details": {}
        }


async def test_elevenlabs() -> Dict[str, Any]:
    """Test ElevenLabs connectivity"""
    try:
        # ElevenLabs is not implemented yet, return mock
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if api_key:
            # In a real implementation, we would test the API here
            return {
                "service": "elevenlabs",
                "status": "pass",
                "message": "ElevenLabs API key configured (test not implemented)",
                "details": {"api_key_present": True}
            }
        else:
            return {
                "service": "elevenlabs",
                "status": "fail",
                "message": "ElevenLabs API key not configured",
                "details": {"api_key_present": False}
            }
    except Exception as e:
        return {
            "service": "elevenlabs",
            "status": "fail",
            "message": str(e),
            "details": {}
        }


async def test_solana() -> Dict[str, Any]:
    """Test Solana connectivity"""
    try:
<<<<<<< HEAD
        solana_service = get_solana_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        health = await solana_service.health_check()
        if health.get("status") == "connected":
            return {
                "service": "solana",
                "status": "pass",
                "message": "Solana RPC connection successful",
                "details": {
<<<<<<< HEAD
                    "network": config.SOLANA_NETWORK,
                    "rpc_url": config.SOLANA_RPC_URL or "https://api.devnet.solana.com",
=======
                    "network": os.getenv("SOLANA_NETWORK", "devnet"),
                    "rpc_url": os.getenv("SOLANA_RPC_URL", "https://api.devnet.solana.com"),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    "mock_mode": solana_service.use_mock
                }
            }
        else:
            return {
                "service": "solana",
                "status": "fail",
                "message": health.get("error", "Connection failed"),
                "details": {"mock_mode": solana_service.use_mock}
            }
    except Exception as e:
<<<<<<< HEAD
        solana_service = get_solana_service()
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "service": "solana",
            "status": "fail",
            "message": str(e),
<<<<<<< HEAD
            "details": {"mock_mode": solana_service.use_mock if solana_service else True}
=======
            "details": {"mock_mode": solana_service.use_mock}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }


async def test_websocket() -> Dict[str, Any]:
    """Test WebSocket service"""
    try:
        # WebSocket is always available in the app
        return {
            "service": "websocket",
            "status": "pass",
            "message": "WebSocket service is running",
            "details": {
                "endpoint": "/ws",
                "active": True
            }
        }
    except Exception as e:
        return {
            "service": "websocket",
            "status": "fail",
            "message": str(e),
            "details": {}
        }
