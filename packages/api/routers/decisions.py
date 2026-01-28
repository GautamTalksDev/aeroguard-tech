"""
Decision Support API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.explainability_service import ExplainabilityService

router = APIRouter()

gemini_service = GeminiService()
mongodb_service = MongoDBService()
explainability_service = ExplainabilityService()


class DecisionRequest(BaseModel):
    decisions: List[Dict[str, Any]] = Field(..., description="List of decisions to analyze")
    signals: List[Dict[str, Any]] = Field(..., description="List of signals to consider")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


@router.post("/analyze")
async def analyze_decisions(request: DecisionRequest):
    """
    Analyze decisions with competing signals, uncertainty, and explainability
    """
    try:
        # Store signals in MongoDB
        for signal in request.signals:
            await mongodb_service.insert_signal(signal)
        
        # Analyze with Gemini
        analysis_result = await gemini_service.analyze_decisions(
            request.decisions,
            request.signals,
            request.context
        )
        
        # Generate comprehensive explanation
        explanation = explainability_service.explain_ranking(
            request.decisions,
            request.signals,
            analysis_result
        )
        
        # Store decisions
        for decision in analysis_result.get("ranked_decisions", []):
            await mongodb_service.insert_decision(decision)
        
        return {
            "analysis": analysis_result,
            "explanation": explanation,
            "timestamp": analysis_result.get("timestamp")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent")
async def get_recent_decisions(limit: int = 10):
    """Get recent decisions"""
    decisions = await mongodb_service.get_recent_decisions(limit)
    return {"decisions": decisions, "count": len(decisions)}


@router.get("/{decision_id}/explanation")
async def get_decision_explanation(decision_id: str):
    """Get detailed explanation for a specific decision"""
    # In real implementation, fetch from DB
    return {
        "decision_id": decision_id,
        "explanation": "Explanation would be fetched from stored analysis",
        "note": "Use /analyze endpoint to get full explanation"
    }

