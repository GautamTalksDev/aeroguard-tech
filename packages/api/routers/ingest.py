"""
Ingest API Endpoints
Handles AeroBeacon payload ingestion
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from src.ai.orchestrator import generate_decision_bundle, OrchestratorError
from src.db import (
    create_incident_from_decision_bundle,
    create_decision_log_from_bundle,
    connect as db_connect
)
from schemas.validator import SchemaValidationError

router = APIRouter()


class AeroBeaconPayload(BaseModel):
    """AeroBeacon payload model"""
    imageBase64: Optional[str] = Field(None, description="Optional base64-encoded image")
    sensor: Optional[Dict[str, Any]] = Field(None, description="Sensor data")
    location: Optional[Dict[str, Any]] = Field(None, description="Location data")
    timestamp: Optional[str] = Field(None, description="ISO 8601 timestamp")
    signals: list = Field(default_factory=list, description="List of signal dictionaries")


@router.post("/beacon")
async def ingest_beacon(payload: AeroBeaconPayload = Body(...)):
    """
    Ingest AeroBeacon payload
    
    Accepts:
    - imageBase64 (optional)
    - sensor (optional)
    - location (optional)
    - timestamp (optional)
    - signals (required, list)
    
    Returns:
    - incident: Created incident data
    - decisionBundle: Generated DecisionBundle
    """
    try:
        # Ensure database connection
        await db_connect()
        
        # Generate incident ID
        import uuid
        incident_id = f"inc_{uuid.uuid4().hex[:12]}"
        
        # Prepare signals (ensure they're in the right format)
        signals = payload.signals or []
        if not signals:
            raise HTTPException(
                status_code=400,
                detail="At least one signal is required in the payload"
            )
        
        # Prepare raw input for hashing
        raw_input = {
            "signals": signals,
            "image_base64": payload.imageBase64,
            "sensor": payload.sensor,
            "location": payload.location
        }
        
        # Generate DecisionBundle using orchestrator (with fallback)
        decision_bundle = None
        orchestrator_error = None
        try:
            decision_bundle = await generate_decision_bundle(
                incident_id=incident_id,
                signals=signals,
                image_base64=payload.imageBase64,
                video_base64=None,  # Not supported yet
                sensor=payload.sensor,
                location=payload.location,
                timestamp=payload.timestamp
            )
        except OrchestratorError as e:
            orchestrator_error = e
            print(f"Orchestrator error: {e.message}")
            # Log error but continue with fallback
        except SchemaValidationError as e:
            orchestrator_error = e
            print(f"Schema validation error: {e.message}")
            # Log error but continue with fallback
        except Exception as e:
            orchestrator_error = e
            print(f"Unexpected orchestrator error: {str(e)}")
            # Log error but continue with fallback
        
        # If orchestrator failed, create a safe fallback bundle
        if decision_bundle is None:
            print("Creating safe fallback DecisionBundle due to orchestrator failure")
            from datetime import datetime
            import uuid
            
            fallback_bundle_id = f"bundle_{uuid.uuid4().hex[:12]}"
            fallback_timestamp = datetime.utcnow().isoformat()
            
            decision_bundle = {
                "bundle_id": fallback_bundle_id,
                "incident_id": incident_id,
                "timestamp": fallback_timestamp,
                "incidentAnalysis": {
                    "incident_type": "unknown_incident",
                    "severity": "low",
                    "confidence": 0.3,
                    "explanation": f"AI orchestrator unavailable. Received {len(signals)} signal(s). Manual review required.",
                    "supporting_factors": [
                        f"{len(signals)} signal(s) received",
                        "AI orchestrator service unavailable",
                        "Requires manual review"
                    ]
                },
                "recommendedAction": "monitor_only",
                "consensus": {
                    "required": False,
                    "modelsAgree": True,
                    "votes": [{
                        "model": "fallback",
                        "vote": "monitor_only",
                        "confidence": 0.3,
                        "reasoning": "AI services unavailable - safe fallback mode"
                    }]
                },
                "voice": {
                    "call_priority": "low",
                    "recipient_role": "security_analyst",
                    "message": f"Incident {incident_id} received but AI analysis unavailable. Manual review required.",
                    "safety_note": "AI services unavailable - verify all details manually"
                },
                "meta": {
                    "prompt_version": "fallback_v1.0.0",
                    "models_used": ["fallback"],
                    "latency_ms": 0,
                    "createdAt": fallback_timestamp
                }
            }
            
            # Log the failure in decision log
            try:
                from src.db import append_decision_log
                await append_decision_log({
                    "incidentId": incident_id,
                    "actor": "system",
                    "actionType": "ai_inference",
                    "modelMeta": {
                        "service": "orchestrator_fallback",
                        "error": str(orchestrator_error) if orchestrator_error else "Unknown error",
                        "fallback": True
                    },
                    "details": {
                        "action": "orchestrator_failure",
                        "error": str(orchestrator_error) if orchestrator_error else "Unknown error",
                        "fallback_bundle_created": True
                    }
                })
            except Exception as log_error:
                print(f"Warning: Failed to log orchestrator failure: {log_error}")
        
        # Create incident in MongoDB
        try:
            created_incident_id = await create_incident_from_decision_bundle(
                bundle=decision_bundle,
                raw_input=raw_input
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create incident: {str(e)}"
            )
        
        # Create decision log entry
        try:
            await create_decision_log_from_bundle(
                bundle=decision_bundle,
                raw_input=raw_input,
                actor="system"
            )
        except Exception as e:
            # Log error but don't fail the request
            print(f"Warning: Failed to create decision log: {e}")
        
        # Get the created incident
        from src.db import get_incident_by_id
        incident = await get_incident_by_id(created_incident_id)
        
        if not incident:
            # Fallback: construct from bundle
            incident = {
                "id": created_incident_id,
                "title": f"{decision_bundle['incidentAnalysis']['incident_type']} Incident",
                "status": "new",
                "severity": decision_bundle["incidentAnalysis"]["severity"],
                "priorityScore": decision_bundle["incidentAnalysis"]["confidence"] * 100,
                "confidence": decision_bundle["incidentAnalysis"]["confidence"],
                "explanation": decision_bundle["incidentAnalysis"]["explanation"],
                "evidence": decision_bundle["incidentAnalysis"]["supporting_factors"],
                "location": payload.location,
                "createdAt": datetime.utcnow().isoformat(),
                "updatedAt": datetime.utcnow().isoformat()
            }
        
        return {
            "incident": incident,
            "decisionBundle": decision_bundle
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error processing beacon: {str(e)}"
        )

