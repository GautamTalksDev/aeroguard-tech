"""
What-If Scenario API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from services.gemini_service import GeminiService
from services.explainability_service import ExplainabilityService

router = APIRouter()

gemini_service = GeminiService()
explainability_service = ExplainabilityService()


class WhatIfRequest(BaseModel):
    base_decisions: List[Dict[str, Any]] = Field(..., description="Original decisions")
    base_signals: List[Dict[str, Any]] = Field(..., description="Original signals")
    scenario_changes: Dict[str, Any] = Field(..., description="What-if scenario changes")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


@router.post("/analyze")
async def analyze_whatif_scenario(request: WhatIfRequest):
    """
    Analyze what-if scenario and compare with base case
    """
    try:
        # Apply scenario changes to signals
        modified_signals = request.base_signals.copy()
        
        # Modify signals based on scenario
        if "signal_modifications" in request.scenario_changes:
            for mod in request.scenario_changes["signal_modifications"]:
                signal_id = mod.get("signal_id")
                for signal in modified_signals:
                    if signal.get("id") == signal_id:
                        signal.update(mod.get("updates", {}))
        
        # Add new signals if specified
        if "new_signals" in request.scenario_changes:
            modified_signals.extend(request.scenario_changes["new_signals"])
        
        # Analyze base case
        base_result = await gemini_service.analyze_decisions(
            request.base_decisions,
            request.base_signals,
            request.context
        )
        
        # Analyze scenario
        scenario_result = await gemini_service.analyze_decisions(
            request.base_decisions,
            modified_signals,
            request.context
        )
        
        # Generate explanation
        whatif_explanation = explainability_service.explain_whatif_scenario(
            base_result,
            scenario_result,
            request.scenario_changes
        )
        
        return {
            "base_analysis": base_result,
            "scenario_analysis": scenario_result,
            "whatif_explanation": whatif_explanation,
            "scenario_changes": request.scenario_changes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reprioritize")
async def reprioritize_decisions(
    decisions: List[Dict[str, Any]] = Body(...),
    new_weights: Dict[str, float] = Body(...)
):
    """
    Reprioritize decisions with new weights
    """
    # Apply new weights to decisions
    reprioritized = []
    for decision in decisions:
        decision_id = decision.get("id")
        weight = new_weights.get(decision_id, 1.0)
        
        new_priority = decision.get("priority_score", 50) * weight
        reprioritized.append({
            **decision,
            "priority_score": max(0, min(100, new_priority)),
            "weight_applied": weight,
            "original_priority": decision.get("priority_score", 50)
        })
    
    # Sort by new priority
    reprioritized.sort(key=lambda x: x["priority_score"], reverse=True)
    
    return {
        "reprioritized_decisions": reprioritized,
        "weights_applied": new_weights
    }

