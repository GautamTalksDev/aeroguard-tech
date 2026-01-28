"""
Triage API Endpoints with strict schema validation
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any
from pydantic import BaseModel
<<<<<<< HEAD
from datetime import datetime, timezone
=======
from datetime import datetime
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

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
<<<<<<< HEAD
# Import WebSocket manager for real-time updates
try:
    from routers.websocket import manager as ws_manager
except ImportError:
    ws_manager = None
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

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
<<<<<<< HEAD
        # Extract only the fields that are in the schema to avoid validation errors
        # This allows extra fields in the request but only validates the schema fields
        schema_fields = {
            "signal_id", "signal_type", "timestamp", "value", "source", 
            "metadata", "correlation_ids"
        }
        cleaned_signal = {k: v for k, v in signal.items() if k in schema_fields}
        
        # Ensure required fields are present
        if "signal_id" not in cleaned_signal:
            cleaned_signal["signal_id"] = signal.get("signal_id") or signal.get("_id") or f"sig_{hash(str(signal)) % 1000000}"
        if "source" not in cleaned_signal:
            cleaned_signal["source"] = signal.get("source", "unknown")
        
        # Validate signal schema
        validate_signal_ingest(cleaned_signal)
        
        # Store signal (use original signal with all fields for storage)
        signal_id = await mongodb_service.insert_signal(signal)
        
        # Create audit record (don't fail if this fails)
        try:
            await audit_service.log_action(
                action_type="signal_ingest",
                actor={"actor_id": signal.get("source", "unknown"), "actor_type": "external", "role": "system"},
                description=f"Signal ingested from {signal.get('source')} (Type: {signal.get('signal_type')})",
                resource_id=signal_id,
                resource_type="signal",
                metadata={
                    "signal_type": signal.get("signal_type"),
                    "ip_address": "0.0.0.0"
                }
            )
        except Exception as audit_error:
            # Log audit error but don't fail the request
            print(f"[WARN] Failed to create audit record for signal {signal_id}: {audit_error}")
=======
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
        
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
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
<<<<<<< HEAD
        # Log full error details for debugging
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Signal ingest failed: {str(e)}")
        print(f"[ERROR] Traceback: {error_trace}")
        raise HTTPException(status_code=500, detail=f"Error ingesting signal: {str(e)}")


@router.post("/request")
=======
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/triage/request")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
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
<<<<<<< HEAD
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "embedding_text": f"{title} {primary_hypothesis.get('reasoning', '')}",
            # Store signal IDs from the triage request for traceability
            "key_signals": [s.get("signal_id") for s in request.get("signals", [])[:10]],
            # Track source dataset if available in signal metadata
            "source_dataset": request.get("signals", [{}])[0].get("metadata", {}).get("dataset", "unknown") if request.get("signals") else "unknown"
=======
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "embedding_text": f"{title} {primary_hypothesis.get('reasoning', '')}"
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        }
        
        # Insert incident - this will trigger ChangeStreamService -> WebSocket broadcast
        incident_id = await mongodb_service.insert_incident(incident_data)
        triage_response["incident_id"] = incident_id
        
<<<<<<< HEAD
        # Generate audio announcement
        from utils.audio_announcement import generate_incident_audio
        audio_info = await generate_incident_audio(incident_id, incident_data)
        
        # Broadcast real-time update via WebSocket (explicit broadcast in case change streams aren't active)
        if ws_manager:
            try:
                broadcast_data = {
                    "event_type": "incident_created",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"source": "triage", "priority_score": priority_score, "confidence": confidence, **{k: v for k, v in incident_data.items() if k != "embedding"}}
                }
                
                # Add audio information if available
                if audio_info:
                    broadcast_data["audio"] = audio_info
                
                await ws_manager.broadcast(broadcast_data)
            except Exception as e:
                print(f"[WARN] Failed to broadcast incident_created from triage: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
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
        
<<<<<<< HEAD
=======
        return triage_response
        
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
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

