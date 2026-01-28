"""
Decision Bundles API Endpoints
Handles creation, retrieval, and action execution for decision bundles
"""
from fastapi import APIRouter, HTTPException, Body, Query
from typing import Dict, Any, List, Optional
<<<<<<< HEAD
from datetime import datetime, timezone
=======
from datetime import datetime
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
import uuid

from services.mongodb_service import MongoDBService
from services.badge_service import BadgeService, BadgeType
from middleware.badge_auth import require_badge
from schemas.validator import validate_decision_bundle, SchemaValidationError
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
badge_service = BadgeService()


@router.post("/")
async def create_decision_bundle(
    bundle: Dict[str, Any] = Body(...),
    wallet_address: Optional[str] = Body(None)
):
    """
    Create a new decision bundle for an incident
    Validates against DecisionBundle schema
    """
    try:
        # Validate schema
        validate_decision_bundle(bundle)
        
        # Ensure bundle_id exists
        if "bundle_id" not in bundle:
            bundle["bundle_id"] = f"bundle_{uuid.uuid4().hex[:12]}"
        
        # Ensure timestamp exists
        if "timestamp" not in bundle:
<<<<<<< HEAD
            bundle["timestamp"] = datetime.now(timezone.utc).isoformat()
=======
            bundle["timestamp"] = datetime.utcnow().isoformat()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        # Insert into MongoDB
        bundle_id = await mongodb_service.insert_decision_bundle(bundle)
        
        # Update incident to link to this bundle
        incident_id = bundle.get("incident_id")
        if incident_id:
            try:
                if mongodb_service.use_mock:
                    for incident in mongodb_service._mock_data["incidents"]:
                        if incident.get("incident_id") == incident_id or incident.get("_id") == incident_id:
                            incident["decision_bundle_id"] = bundle_id
                            break
                else:
                    await mongodb_service.db["incidents"].update_one(
                        {"$or": [{"incident_id": incident_id}, {"_id": incident_id}]},
<<<<<<< HEAD
                        {"$set": {"decision_bundle_id": bundle_id, "updated_at": datetime.now(timezone.utc).isoformat()}}
=======
                        {"$set": {"decision_bundle_id": bundle_id, "updated_at": datetime.utcnow().isoformat()}}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    )
            except Exception as e:
                print(f"Warning: Failed to link bundle to incident: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "decision_bundle_created",
                    "incident_id": incident_id,
                    "bundle_id": bundle_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"bundle_id": bundle_id, "status": "created"}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast decision_bundle_created: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "bundle_id": bundle_id,
            "status": "created",
            "bundle": bundle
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
        raise HTTPException(status_code=500, detail=f"Error creating decision bundle: {str(e)}")


@router.get("/{bundle_id}")
async def get_decision_bundle(bundle_id: str):
    """Get specific decision bundle by ID"""
    bundle = await mongodb_service.get_decision_bundle(bundle_id)
    if not bundle:
        raise HTTPException(status_code=404, detail=f"Decision bundle {bundle_id} not found")
    return {"bundle": bundle}


@router.get("/incident/{incident_id}")
async def get_decision_bundles_for_incident(
    incident_id: str,
    limit: int = Query(50, ge=1, le=100)
):
    """Get all decision bundles for an incident, sorted by timestamp (newest first)"""
<<<<<<< HEAD
    try:
        # Handle mock mode
        if mongodb_service.use_mock or mongodb_service.db is None:
            # Return empty list in mock mode if no bundles exist
            return {
                "incident_id": incident_id,
                "bundles": [],
                "count": 0
            }
        
        bundles = await mongodb_service.get_decision_bundles_for_incident(incident_id, limit)
        return {
            "incident_id": incident_id,
            "bundles": bundles,
            "count": len(bundles)
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Error getting decision bundles for incident {incident_id}: {error_msg}")
        print(f"Traceback: {error_trace[:500]}")
        # Return empty list instead of error to prevent frontend crashes
        return {
            "incident_id": incident_id,
            "bundles": [],
            "count": 0,
            "error": error_msg
        }
=======
    bundles = await mongodb_service.get_decision_bundles_for_incident(incident_id, limit)
    return {
        "incident_id": incident_id,
        "bundles": bundles,
        "count": len(bundles)
    }
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


@router.get("/{bundle_id}/log")
async def get_decision_log(bundle_id: str):
    """Get decision log entries for a bundle"""
    bundle = await mongodb_service.get_decision_bundle(bundle_id)
    if not bundle:
        raise HTTPException(status_code=404, detail=f"Decision bundle {bundle_id} not found")
    
    return {
        "bundle_id": bundle_id,
        "decision_log": bundle.get("decision_log", [])
    }


@router.post("/{bundle_id}/dispatch")
async def dispatch_incident(
    bundle_id: str,
    wallet_address: str = Body(...),
    override_reason: Optional[str] = Body(None)
):
    """
    Dispatch incident (execute system recommendation)
    Requires badge verification if gate enabled
    Appends to decision_log
    Updates incident status to 'dispatched'
    """
    try:
        # Get bundle
        bundle = await mongodb_service.get_decision_bundle(bundle_id)
        if not bundle:
            raise HTTPException(status_code=404, detail=f"Decision bundle {bundle_id} not found")
        
        # Check dispatch gate
        dispatch_gate = bundle.get("action_gates", {}).get("dispatch", {})
        if not dispatch_gate.get("enabled", False):
            raise HTTPException(status_code=403, detail="Dispatch action is not enabled for this bundle")
        
        # Verify badge if required
        if dispatch_gate.get("badge_required", False):
            badge_type_str = dispatch_gate.get("badge_type", "VERIFIED_ANALYST")
            try:
                badge_type = BadgeType(badge_type_str)
            except ValueError:
                badge_type = BadgeType.VERIFIED_ANALYST
            
            await require_badge(wallet_address, "dispatch", badge_type)
        
        # Create log entry
        log_entry = {
            "log_id": f"log_{uuid.uuid4().hex[:12]}",
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "decision": "dispatch",
            "actor": {
                "actor_id": wallet_address,
                "actor_type": "analyst",
                "wallet_address": wallet_address
            },
            "reasoning": override_reason or bundle.get("system_recommendation", {}).get("reasoning", "Dispatched per system recommendation"),
            "confidence": bundle.get("system_recommendation", {}).get("confidence", 0.0),
            "metadata": {
                "override": override_reason is not None
            }
        }
        
        # Append to decision log
        await mongodb_service.append_decision_log_entry(bundle_id, log_entry)
        
        # Update incident status
        incident_id = bundle.get("incident_id")
        if incident_id:
            try:
                if mongodb_service.use_mock:
                    for incident in mongodb_service._mock_data["incidents"]:
                        if incident.get("incident_id") == incident_id or incident.get("_id") == incident_id:
                            incident["status"] = "dispatched"
<<<<<<< HEAD
                            incident["updated_at"] = datetime.now(timezone.utc).isoformat()
=======
                            incident["updated_at"] = datetime.utcnow().isoformat()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                            break
                else:
                    await mongodb_service.db["incidents"].update_one(
                        {"$or": [{"incident_id": incident_id}, {"_id": incident_id}]},
<<<<<<< HEAD
                        {"$set": {"status": "dispatched", "updated_at": datetime.now(timezone.utc).isoformat()}}
=======
                        {"$set": {"status": "dispatched", "updated_at": datetime.utcnow().isoformat()}}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    )
            except Exception as e:
                print(f"Warning: Failed to update incident status: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "incident_updated",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"status": "dispatched", "action": "dispatch", "bundle_id": bundle_id}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast incident_updated: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        # Get updated bundle
        updated_bundle = await mongodb_service.get_decision_bundle(bundle_id)
        
        return {
            "bundle_id": bundle_id,
            "status": "dispatched",
            "log_entry": log_entry,
            "bundle": updated_bundle
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error dispatching incident: {str(e)}")


@router.post("/{bundle_id}/freeze")
async def freeze_incident(
    bundle_id: str,
    duration_seconds: int = Body(...),
    wallet_address: str = Body(...),
    reason: str = Body(...)
):
    """
    Freeze incident flow
    Requires badge verification
    Appends to decision_log
    Updates incident status to 'frozen'
    """
    try:
        # Get bundle
        bundle = await mongodb_service.get_decision_bundle(bundle_id)
        if not bundle:
            raise HTTPException(status_code=404, detail=f"Decision bundle {bundle_id} not found")
        
        # Check freeze gate
        freeze_gate = bundle.get("action_gates", {}).get("freeze", {})
        if not freeze_gate.get("enabled", False):
            raise HTTPException(status_code=403, detail="Freeze action is not enabled for this bundle")
        
        # Verify badge if required
        if freeze_gate.get("badge_required", False):
            badge_type_str = freeze_gate.get("badge_type", "VERIFIED_ANALYST")
            try:
                badge_type = BadgeType(badge_type_str)
            except ValueError:
                badge_type = BadgeType.VERIFIED_ANALYST
            
            await require_badge(wallet_address, "freeze", badge_type)
        
        # Validate duration
        max_duration = freeze_gate.get("max_duration_seconds", 3600)
        if duration_seconds > max_duration:
            raise HTTPException(
                status_code=400,
                detail=f"Duration {duration_seconds}s exceeds maximum allowed duration {max_duration}s"
            )
        
        # Create log entry
        log_entry = {
            "log_id": f"log_{uuid.uuid4().hex[:12]}",
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "decision": "freeze",
            "actor": {
                "actor_id": wallet_address,
                "actor_type": "analyst",
                "wallet_address": wallet_address
            },
            "reasoning": reason,
            "metadata": {
                "duration_seconds": duration_seconds,
                "max_duration_seconds": max_duration
            }
        }
        
        # Append to decision log
        await mongodb_service.append_decision_log_entry(bundle_id, log_entry)
        
        # Update incident status
        incident_id = bundle.get("incident_id")
        if incident_id:
            try:
                if mongodb_service.use_mock:
                    for incident in mongodb_service._mock_data["incidents"]:
                        if incident.get("incident_id") == incident_id or incident.get("_id") == incident_id:
                            incident["status"] = "frozen"
<<<<<<< HEAD
                            incident["updated_at"] = datetime.now(timezone.utc).isoformat()
                            incident["frozen_until"] = (datetime.now(timezone.utc).timestamp() + duration_seconds).isoformat()
                            break
                else:
                    frozen_until = datetime.now(timezone.utc).timestamp() + duration_seconds
=======
                            incident["updated_at"] = datetime.utcnow().isoformat()
                            incident["frozen_until"] = (datetime.utcnow().timestamp() + duration_seconds).isoformat()
                            break
                else:
                    frozen_until = datetime.utcnow().timestamp() + duration_seconds
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                    await mongodb_service.db["incidents"].update_one(
                        {"$or": [{"incident_id": incident_id}, {"_id": incident_id}]},
                        {
                            "$set": {
                                "status": "frozen",
<<<<<<< HEAD
                                "updated_at": datetime.now(timezone.utc).isoformat(),
=======
                                "updated_at": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                                "frozen_until": datetime.fromtimestamp(frozen_until).isoformat()
                            }
                        }
                    )
            except Exception as e:
                print(f"Warning: Failed to update incident status: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "incident_updated",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"status": "frozen", "action": "freeze", "bundle_id": bundle_id, "duration_seconds": duration_seconds}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast incident_updated: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        # Get updated bundle
        updated_bundle = await mongodb_service.get_decision_bundle(bundle_id)
        
        return {
            "bundle_id": bundle_id,
            "status": "frozen",
            "duration_seconds": duration_seconds,
            "log_entry": log_entry,
            "bundle": updated_bundle
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error freezing incident: {str(e)}")


@router.post("/{bundle_id}/request-evidence")
async def request_evidence(
    bundle_id: str,
    evidence_types: List[str] = Body(...),
    priority: str = Body("medium"),
    wallet_address: Optional[str] = Body(None)
):
    """
    Request additional evidence for incident
    Appends to decision_log
    Adds to evidence_requests array
    Updates incident status
    """
    try:
        # Get bundle
        bundle = await mongodb_service.get_decision_bundle(bundle_id)
        if not bundle:
            raise HTTPException(status_code=404, detail=f"Decision bundle {bundle_id} not found")
        
        # Check request_evidence gate
        evidence_gate = bundle.get("action_gates", {}).get("request_evidence", {})
        if not evidence_gate.get("enabled", False):
            raise HTTPException(status_code=403, detail="Request evidence action is not enabled for this bundle")
        
        # Validate priority
        valid_priorities = ["low", "medium", "high", "critical"]
        if priority not in valid_priorities:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid priority: {priority}. Must be one of: {', '.join(valid_priorities)}"
            )
        
        # Check max requests
        max_requests = evidence_gate.get("max_requests", 5)
        current_requests = len(bundle.get("evidence_requests", []))
        if current_requests >= max_requests:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum evidence requests ({max_requests}) already reached"
            )
        
        # Create evidence requests
        new_requests = []
        for evidence_type in evidence_types:
            request_id = f"req_{uuid.uuid4().hex[:12]}"
            evidence_request = {
                "request_id": request_id,
                "evidence_type": evidence_type,
                "priority": priority,
                "status": "pending",
<<<<<<< HEAD
                "requested_at": datetime.now(timezone.utc).isoformat(),
=======
                "requested_at": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "metadata": {
                    "requested_by": wallet_address or "system"
                }
            }
            new_requests.append(evidence_request)
        
        # Update evidence_requests array
        current_evidence_requests = bundle.get("evidence_requests", [])
        updated_evidence_requests = current_evidence_requests + new_requests
        
        # Create log entry
        log_entry = {
            "log_id": f"log_{uuid.uuid4().hex[:12]}",
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "decision": "request_evidence",
            "actor": {
                "actor_id": wallet_address or "system",
                "actor_type": "analyst" if wallet_address else "system",
                "wallet_address": wallet_address
            },
            "reasoning": f"Requested evidence: {', '.join(evidence_types)} (priority: {priority})",
            "metadata": {
                "evidence_types": evidence_types,
                "priority": priority,
                "request_ids": [req["request_id"] for req in new_requests]
            }
        }
        
        # Update bundle
        await mongodb_service.update_decision_bundle(
            bundle_id,
            {"evidence_requests": updated_evidence_requests}
        )
        
        # Append to decision log
        await mongodb_service.append_decision_log_entry(bundle_id, log_entry)
        
        # Update incident status if needed
        incident_id = bundle.get("incident_id")
        if incident_id:
            try:
                if mongodb_service.use_mock:
                    for incident in mongodb_service._mock_data["incidents"]:
                        if incident.get("incident_id") == incident_id or incident.get("_id") == incident_id:
                            if incident.get("status") == "new":
                                incident["status"] = "triaging"
<<<<<<< HEAD
                                incident["updated_at"] = datetime.now(timezone.utc).isoformat()
=======
                                incident["updated_at"] = datetime.utcnow().isoformat()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                            break
                else:
                    # Only update if status is "new"
                    await mongodb_service.db["incidents"].update_one(
                        {
                            "$or": [{"incident_id": incident_id}, {"_id": incident_id}],
                            "status": "new"
                        },
                        {
                            "$set": {
                                "status": "triaging",
<<<<<<< HEAD
                                "updated_at": datetime.now(timezone.utc).isoformat()
=======
                                "updated_at": datetime.utcnow().isoformat()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                            }
                        }
                    )
            except Exception as e:
                print(f"Warning: Failed to update incident status: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "incident_updated",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"status": "triaging", "action": "request_evidence", "bundle_id": bundle_id, "evidence_types": evidence_types}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast incident_updated: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        # Get updated bundle
        updated_bundle = await mongodb_service.get_decision_bundle(bundle_id)
        
        return {
            "bundle_id": bundle_id,
            "status": "evidence_requested",
            "evidence_requests": new_requests,
            "log_entry": log_entry,
            "bundle": updated_bundle
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error requesting evidence: {str(e)}")

