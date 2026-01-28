"""
Debug/Proof Endpoint - Verifiable Evidence of Advanced Features
"""
from fastapi import APIRouter
from typing import Dict, Any, List
from datetime import datetime, timedelta
import os

from services.mongodb_service import MongoDBService
from services.gemini_service import GeminiService
from services.solana_service import SolanaService

router = APIRouter()

mongodb_service = MongoDBService()
gemini_service = GeminiService()
solana_service = SolanaService()

# In-memory metrics storage (last 100 calls)
_metrics_history: List[Dict[str, Any]] = []
MAX_HISTORY = 100


def record_metric(metric: Dict[str, Any]):
    """Record a metric for proof tracking"""
    _metrics_history.append({
        **metric,
        "recorded_at": datetime.utcnow().isoformat()
    })
    # Keep only last 100
    if len(_metrics_history) > MAX_HISTORY:
        _metrics_history.pop(0)


@router.get("/proof")
async def get_proof_data():
    """
    Get verifiable proof of all advanced features
    Returns non-secret details about service usage
    """
    # Get recent audit logs with provider details
    recent_audits = []
    try:
        audit_records = await mongodb_service.db["audit"].find().sort("timestamp", -1).limit(20).to_list(length=20) if not mongodb_service.use_mock else []
        
        for audit in audit_records:
            # Extract provider details
            metadata = audit.get("metadata", {})
            proof_entry = {
                "timestamp": audit.get("timestamp"),
                "action": audit.get("action_type"),
                "actor": audit.get("actor", {}).get("actor_id"),
                "provider_details": {}
            }
            
            # LLM details
            if "models_used" in metadata:
                proof_entry["provider_details"]["llm"] = {
                    "models": metadata.get("models_used"),
                    "confidence": metadata.get("confidence"),
                    "latency_ms": metadata.get("latency_ms")
                }
            
            # ElevenLabs details
            if "provider" in metadata and metadata["provider"] == "elevenlabs":
                proof_entry["provider_details"]["elevenlabs"] = {
                    "request_id": metadata.get("request_id"),
                    "latency_ms": metadata.get("latency_ms"),
                    "voice_id": metadata.get("voice_id"),
                    "status": metadata.get("status")
                }
            
            # Solana details
            if "tx_signature" in metadata:
                proof_entry["provider_details"]["solana"] = {
                    "tx_signature": metadata.get("tx_signature"),
                    "status": metadata.get("tx_status"),
                    "network": metadata.get("network")
                }
            
            recent_audits.append(proof_entry)
    except Exception as e:
        recent_audits = [{"error": str(e)}]
    
    # Current service status
    services_status = {
        "gemini": {
            "enabled": not gemini_service.use_mock,
            "model": gemini_service.model_name if hasattr(gemini_service, 'model_name') else "gemini-pro",
            "provider": "Google Gemini",
            "mock_mode": gemini_service.use_mock
        },
        "openrouter": {
            "enabled": os.getenv("OPENROUTER_API_KEY") is not None and os.getenv("USE_MOCK_OPENROUTER", "true").lower() != "true",
            "model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"),
            "provider": "OpenRouter",
            "mock_mode": os.getenv("USE_MOCK_OPENROUTER", "true").lower() == "true"
        },
        "elevenlabs": {
            "enabled": os.getenv("ELEVENLABS_API_KEY") is not None and os.getenv("USE_MOCK_ELEVENLABS", "true").lower() != "true",
            "provider": "ElevenLabs",
            "voice_id": os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
            "mock_mode": os.getenv("USE_MOCK_ELEVENLABS", "true").lower() == "true"
        },
        "solana": {
            "enabled": not solana_service.use_mock,
            "network": os.getenv("SOLANA_NETWORK", "devnet"),
            "rpc_url": os.getenv("SOLANA_RPC_URL", "https://api.devnet.solana.com"),
            "provider": "Solana",
            "mock_mode": solana_service.use_mock
        },
        "mongodb": {
            "enabled": not mongodb_service.use_mock,
            "database": mongodb_service.db_name,
            "provider": "MongoDB Atlas",
            "vector_search_enabled": not mongodb_service.use_mock,
            "mock_mode": mongodb_service.use_mock
        },
        "websocket": {
            "enabled": True,
            "active_connections": 0,  # WebSocket connections (not tracked in this version)
            "provider": "FastAPI WebSocket"
        },
        "snowflake": {
            "enabled": False,
            "provider": "Snowflake",
            "mock_mode": True,
            "note": "Not implemented yet"
        }
    }
    
    # Recent metrics from in-memory storage
    recent_metrics = _metrics_history[-20:] if _metrics_history else []
    
    # Vector search proof (if available)
    vector_search_proof = []
    try:
        if not mongodb_service.use_mock:
            # Get recent incidents with embeddings
            incidents_with_embeddings = await mongodb_service.db["incidents"].find(
                {"embedding": {"$exists": True}}
            ).limit(5).to_list(length=5)
            
            for inc in incidents_with_embeddings:
                vector_search_proof.append({
                    "incident_id": inc.get("incident_id"),
                    "has_embedding": True,
                    "embedding_dimension": len(inc.get("embedding", [])),
                    "embedding_updated_at": inc.get("embedding_updated_at")
                })
    except Exception as e:
        vector_search_proof = [{"error": str(e)}]
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "services": services_status,
        "recent_audits": recent_audits,
        "recent_metrics": recent_metrics,
        "vector_search_proof": vector_search_proof,
        "proof_metadata": {
            "audit_log_count": len(recent_audits),
            "metrics_count": len(recent_metrics),
            "vector_embeddings_count": len(vector_search_proof)
        }
    }


@router.get("/metrics")
async def get_metrics():
    """
    Get system metrics (similar to /proof but focused on performance)
    """
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "gemini": {
                "model": gemini_service.model_name if hasattr(gemini_service, 'model_name') else "gemini-pro",
                "mock_mode": gemini_service.use_mock
            },
            "mongodb": {
                "connected": not mongodb_service.use_mock,
                "database": mongodb_service.db_name
            },
            "websocket": {
                "active_connections": 0  # Not tracked
            }
        },
        "recent_calls": _metrics_history[-10:] if _metrics_history else []
    }
