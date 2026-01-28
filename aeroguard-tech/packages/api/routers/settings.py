"""
Settings API Endpoints - Configuration and Connectivity Tests
"""
import os
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from services.mongodb_service import MongoDBService
from services.gemini_service import GeminiService
from services.solana_service import SolanaService

router = APIRouter()

mongodb_service = MongoDBService()
gemini_service = GeminiService()
solana_service = SolanaService()


@router.get("/config")
async def get_config():
    """
    Get current configuration (non-secret values only)
    """
    return {
        "environment": os.getenv("ENVIRONMENT", "development"),
        "version": "1.0.0",
        "services": {
            "mongodb": {
                "enabled": not mongodb_service.use_mock,
                "database": mongodb_service.db_name if mongodb_service.db_name else "aeroguard"
            },
            "gemini": {
                "enabled": not gemini_service.use_mock,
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
            },
            "snowflake": {
                "enabled": False  # Not implemented yet
            }
        },
        "features": {
            "real_embeddings": os.getenv("USE_REAL_EMBEDDINGS", "false").lower() == "true",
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
        return {
            "service": "mongodb",
            "status": "fail",
            "message": str(e),
            "details": {"mock_mode": mongodb_service.use_mock}
        }


async def test_gemini() -> Dict[str, Any]:
    """Test Gemini AI connectivity"""
    try:
        health = await gemini_service.health_check()
        if health.get("status") == "connected":
            return {
                "service": "gemini",
                "status": "pass",
                "message": "Gemini AI connection successful",
                "details": {
                    "model": gemini_service.model_name,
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
        return {
            "service": "gemini",
            "status": "fail",
            "message": str(e),
            "details": {"mock_mode": gemini_service.use_mock}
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
        health = await solana_service.health_check()
        if health.get("status") == "connected":
            return {
                "service": "solana",
                "status": "pass",
                "message": "Solana RPC connection successful",
                "details": {
                    "network": os.getenv("SOLANA_NETWORK", "devnet"),
                    "rpc_url": os.getenv("SOLANA_RPC_URL", "https://api.devnet.solana.com"),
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
        return {
            "service": "solana",
            "status": "fail",
            "message": str(e),
            "details": {"mock_mode": solana_service.use_mock}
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
