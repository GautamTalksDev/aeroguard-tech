"""
Signals API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any
from pydantic import BaseModel

from services.mongodb_service import MongoDBService

router = APIRouter()
mongodb_service = MongoDBService()


class SignalRequest(BaseModel):
    signals: List[Dict[str, Any]]


@router.post("/")
async def create_signals(request: SignalRequest):
    """Create new signals"""
    signal_ids = []
    for signal in request.signals:
        signal_id = await mongodb_service.insert_signal(signal)
        signal_ids.append(signal_id)
    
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

