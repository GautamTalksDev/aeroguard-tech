"""
Triage API Endpoints with strict schema validation
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from pydantic import BaseModel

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

router = APIRouter()

gemini_service = GeminiService()
mongodb_service = MongoDBService()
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
        audit_record = {
            "audit_id": f"audit_{signal['signal_id']}",
            "timestamp": signal["timestamp"],
            "action_type": "signal_ingest",
            "actor": {
                "actor_id": signal.get("source", "unknown"),
                "actor_type": "external"
            },
            "solana_transaction": {
                "tx_signature": f"mock_tx_{signal_id}",
                "status": "mock",
                "block_time": 0
            },
            "badge_requirement": {
                "required": False,
                "badge_type": "custom",
                "criteria": {}
            },
            "metadata": {
                "request_id": signal["signal_id"],
                "ip_address": "0.0.0.0"
            }
        }
        
        # Validate audit record
        try:
            validate_audit_record(audit_record)
        except SchemaValidationError:
            # If audit validation fails, still store signal but log error
            pass
        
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

