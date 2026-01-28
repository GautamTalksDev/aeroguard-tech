"""
Signals API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any
from pydantic import BaseModel

from services.mongodb_service import MongoDBService
<<<<<<< HEAD
# Import WebSocket manager for real-time updates
try:
    from routers.websocket import manager as ws_manager
except ImportError:
    ws_manager = None
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

router = APIRouter()
mongodb_service = MongoDBService()


class SignalRequest(BaseModel):
    signals: List[Dict[str, Any]]


@router.post("/")
async def create_signals(request: SignalRequest):
    """Create new signals"""
    signal_ids = []
<<<<<<< HEAD
    incident_ids = set()
    
    for signal in request.signals:
        signal_id = await mongodb_service.insert_signal(signal)
        signal_ids.append(signal_id)
        
        # Track incident IDs if signal is linked to incidents
        incident_id = signal.get("incident_id") or signal.get("metadata", {}).get("incident_id")
        if incident_id:
            incident_ids.add(incident_id)
    
    # Broadcast real-time updates for affected incidents
    if ws_manager and incident_ids:
        try:
            for incident_id in incident_ids:
                await ws_manager.broadcast({
                    "event_type": "signal_created",
                    "incident_id": incident_id,
                    "timestamp": signal.get("timestamp"),
                    "data": {"signal_ids": signal_ids, "count": len(signal_ids)}
                })
        except Exception as e:
            print(f"[WARN] Failed to broadcast signal_created: {e}")
=======
    for signal in request.signals:
        signal_id = await mongodb_service.insert_signal(signal)
        signal_ids.append(signal_id)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    
    return {"signal_ids": signal_ids, "count": len(signal_ids)}


@router.get("/recent")
async def get_recent_signals(limit: int = 10):
    """Get recent signals"""
    signals = await mongodb_service.get_recent_signals(limit)
    return {"signals": signals, "count": len(signals)}


@router.post("/vector-search")
async def vector_search_signals(
    query: str = Body(..., embed=True),
    limit: int = 10
):
    """Vector search for similar signals"""
    # In real implementation, generate embedding from query
    # For now, use mock vector
    mock_vector = [0.1] * 384  # Typical embedding dimension
    
    results = await mongodb_service.vector_search(mock_vector, limit)
    return {"results": results, "query": query, "count": len(results)}

