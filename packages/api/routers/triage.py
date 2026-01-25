"""
Triage API Endpoints with strict schema validation
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from pydantic import BaseModel
from datetime import datetime

from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.explainability_service import ExplainabilityService
from services.triage_agent import TriageAgent
from services.badge_service import BadgeService, BadgeType
from middleware.badge_auth import require_badge
from schemas.validator import (
    validate_signal_ingest,
    validate_triage_request,
    validate_triage_response,
    validate_gemini_function_call,
    validate_audit_record,
    SchemaValidationError
)
from schemas.schemas import EXAMPLE_REGISTRY

from services.audit_service import AuditService

router = APIRouter()

gemini_service = GeminiService()
mongodb_service = MongoDBService()
audit_service = AuditService(mongodb_service)
explainability_service = ExplainabilityService()
triage_agent = TriageAgent()
badge_service = BadgeService()


@router.post("/signal/ingest")
async def ingest_signal(signal: Dict[str, Any] = Body(...)):
    """
    Ingest a time-series signal event
    Strictly validates against SignalIngest schema
    """
    try:
        validate_signal_ingest(signal)
        
        # Store signal
        signal_id = await mongodb_service.insert_signal(signal)
        
        # Create audit record
        # Create audit record
        await audit_service.log_action(
            action_type="signal_ingest",
            actor={"actor_id": signal.get("source", "unknown"), "actor_type": "external", "role": "system"},
            description=f"Signal ingested from {signal.get('source')} (Type: {signal.get('type')})",
            resource_id=signal_id,
            resource_type="signal",
            metadata={
                "signal_type": signal.get("type"),
                "ip_address": "0.0.0.0"
            }
        )
        
        
        return {
            "status": "success",
            "signal_id": signal_id,
            "message": "Signal ingested and validated"
        }
    except SchemaValidationError as e:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Schema validation failed",
                "message": e.message,
                "errors": e.errors
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/triage/request")
async def triage_request(request: Dict[str, Any] = Body(...)):
    """
    Process triage request with competing signals using Gemini Triage Agent
    Strictly validates input and output with auto-retry on validation failure
    """
    try:
        # Validate input
        validate_triage_request(request)
        
        # Use Triage Agent (handles function calling, validation, retries)
        triage_response = await triage_agent.analyze_triage(request)
        
        # Validate response (agent should have already validated, but double-check)
        validate_triage_response(triage_response)
        
        # Store function calls if any
        function_calls = triage_response.get("analysis_metadata", {}).get("function_calls", [])
        if function_calls:
            # Process function calls (could trigger actions)
            for func_call in function_calls:
                # Function calls are logged/stored but not executed automatically
                # They can be processed by separate endpoints if needed
                pass
        
        # PERSISTENCE: Save result as a new incident
        # Extract priority/severity from response
        confidence = triage_response.get("confidence", 0.5)
        conflict = triage_response.get("conflict_score", 0)
        priority_score = int(confidence * 100)
        
        severity = "medium"
        if priority_score > 80: severity = "critical"
        elif priority_score > 60: severity = "high"
        elif priority_score < 30: severity = "low"
        
        # Hypotheses as explanation
        hypotheses = triage_response.get("hypotheses", [])
        primary_hypothesis = hypotheses[0] if hypotheses else {}
        title = primary_hypothesis.get("description", "Triaged Incident")
        if len(title) > 100: title = title[:97] + "..."
        
        incident_data = {
            "title": title,
            "description": primary_hypothesis.get("reasoning", "No detailed reasoning provided."),
            "type": "triage_result",
            "source": "triage_agent",
            "priority_score": priority_score,
            "confidence": confidence,
            "conflict_score": conflict,
            "severity": severity,
            "status": "new",
            "hypotheses": hypotheses,
            "missing_evidence": triage_response.get("missing_evidence", []),
            "analysis_metadata": triage_response.get("analysis_metadata", {}),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "embedding_text": f"{title} {primary_hypothesis.get('reasoning', '')}"
        }
        
        # Insert incident - this will trigger ChangeStreamService -> WebSocket broadcast
        incident_id = await mongodb_service.insert_incident(incident_data)
        triage_response["incident_id"] = incident_id
        
        # Log Triage Run
        await audit_service.log_action(
            action_type="triage_run",
            actor={"actor_id": "triage_agent", "actor_type": "system", "role": "agent"},
            description=f"Triage Analysis completed for {len(hypotheses)} hypotheses. Priority: {priority_score}",
            resource_id=incident_id,
            resource_type="incident",
            metadata={
                "request_id": request.get("request_id"),
                "models_used": ["gemini-pro"],
                "confidence": confidence,
                "conflict_score": conflict
            }
        )
        
        return triage_response
        
        return triage_response
        
    except SchemaValidationError as e:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Schema validation failed",
                "message": e.message,
                "errors": e.errors
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/function-call")
async def handle_function_call(
    function_call: Dict[str, Any] = Body(...),
    wallet_address: str = Body(None, description="Wallet address for badge verification")
):
    """
    Handle Gemini function call
    Validates function call schema and badge requirements
    """
    try:
        validate_gemini_function_call(function_call)
        
        # Process function call based on type
        function_name = function_call["function_name"]
        params = function_call["parameters"]
        
        # Check badge requirements for freeze and escalate
        if function_name in ["freeze_flow", "escalate_to_human"]:
            if not wallet_address:
                raise HTTPException(
                    status_code=400,
                    detail="wallet_address required for freeze_flow and escalate_to_human actions"
                )
            
            required_badge = BadgeType.VERIFIED_ANALYST
            await require_badge(wallet_address, function_name, required_badge)
        
        result = {
            "call_id": function_call.get("call_id", "unknown"),
            "function_name": function_name,
            "status": "processed",
            "result": {}
        }
        
        if function_name == "request_more_evidence":
            result["result"] = {
                "evidence_requested": params["evidence_types"],
                "priority": params["priority"]
            }
        elif function_name == "freeze_flow":
            result["result"] = {
                "frozen": True,
                "duration_seconds": params["duration_seconds"],
                "badge_verified": True,
                "wallet": wallet_address
            }
        elif function_name == "link_incidents":
            result["result"] = {
                "linked": True,
                "incident_ids": params["incident_ids"]
            }
        elif function_name == "escalate_to_human":
            result["result"] = {
                "escalated": True,
                "severity": params["severity"],
                "badge_verified": True,
                "wallet": wallet_address
            }
        
        return result
        
    except SchemaValidationError as e:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Schema validation failed",
                "message": e.message,
                "errors": e.errors
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schemas/{schema_name}/example")
async def get_schema_example(schema_name: str):
    """Get example for a schema"""
    if schema_name not in EXAMPLE_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Schema {schema_name} not found")
    
    example = EXAMPLE_REGISTRY[schema_name]
    return {
        "schema_name": schema_name,
        "example": example
    }


@router.get("/schemas/{schema_name}")
async def get_schema(schema_name: str):
    """Get schema definition"""
    from schemas.schemas import SCHEMA_REGISTRY
    
    if schema_name not in SCHEMA_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Schema {schema_name} not found")
    
    return {
        "schema_name": schema_name,
        "schema": SCHEMA_REGISTRY[schema_name]
    }

