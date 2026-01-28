"""
MongoDB Repository Functions
Provides data access layer for incidents, decision_logs, and responders
"""
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase, AsyncIOMotorCollection
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError

from src.db.mongo import get_db, mongo_connection
from src.db.db_models import (
    IncidentModel,
    DecisionLogModel,
    ResponderModel,
    INCIDENTS_COLLECTION,
    DECISION_LOGS_COLLECTION,
    RESPONDERS_COLLECTION,
    incident_to_dict,
    decision_log_to_dict,
    responder_to_dict
)
from src.db.hash_utils import (
    hash_decision_bundle_input,
    hash_decision_bundle_output,
    hash_incident_data
)


# Mock data storage (for when MongoDB is not available)
_mock_incidents: List[Dict[str, Any]] = []
_mock_decision_logs: List[Dict[str, Any]] = []
_mock_responders: List[Dict[str, Any]] = []


async def _get_collection(collection_name: str) -> Optional[AsyncIOMotorCollection]:
    """Get MongoDB collection or return None for mock mode"""
    db = await get_db()
    if db is None:
        return None
    return db[collection_name]


async def _ensure_indexes():
    """Ensure indexes exist on collections"""
    if mongo_connection.use_mock:
        return
    
    db = await get_db()
    if db is None:
        return
    
    # Incidents indexes
    incidents_col = db[INCIDENTS_COLLECTION]
    # Use sparse index to allow null values (some old documents may have null id)
    try:
        await incidents_col.create_index([("id", ASCENDING)], unique=True, sparse=True)
    except Exception as e:
        # Index might already exist or have conflicts - try to drop and recreate
        try:
            await incidents_col.drop_index("id_1")
            await incidents_col.create_index([("id", ASCENDING)], unique=True, sparse=True)
        except Exception:
            # If drop fails, index might not exist or be different - just log and continue
            print(f"⚠️ Could not create id index: {e}")
    await incidents_col.create_index([("status", ASCENDING)])
    await incidents_col.create_index([("severity", ASCENDING)])
    await incidents_col.create_index([("priorityScore", DESCENDING)])
    await incidents_col.create_index([("createdAt", DESCENDING)])
    
    # Decision logs indexes
    logs_col = db[DECISION_LOGS_COLLECTION]
    await logs_col.create_index([("incidentId", ASCENDING)])
    await logs_col.create_index([("actor", ASCENDING)])
    await logs_col.create_index([("actionType", ASCENDING)])
    await logs_col.create_index([("createdAt", DESCENDING)])
    await logs_col.create_index([("input_hash", ASCENDING)])
    await logs_col.create_index([("output_hash", ASCENDING)])
    
    # Responders indexes
    responders_col = db[RESPONDERS_COLLECTION]
    await responders_col.create_index([("id", ASCENDING)], unique=True)
    await responders_col.create_index([("status", ASCENDING)])


# ============================================================================
# Incident Repository Functions
# ============================================================================

async def create_incident_from_decision_bundle(
    bundle: Dict[str, Any],
    raw_input: Dict[str, Any]
) -> str:
    """
    Create an incident from a DecisionBundle
    
    Args:
        bundle: DecisionBundle dictionary
        raw_input: Raw input data (signals, image, sensor, location)
    
    Returns:
        Incident ID
    """
    incident_analysis = bundle.get("incidentAnalysis", {})
    
    # Extract location from raw_input or bundle
    location = raw_input.get("location") or {}
    
    # Build incident data
    incident_data = {
        "id": bundle.get("incident_id"),
        "title": f"{incident_analysis.get('incident_type', 'Unknown')} Incident",
        "location": location,
        "status": "new",
        "severity": incident_analysis.get("severity", "medium"),
        "priorityScore": incident_analysis.get("confidence", 0.5) * 100,
        "confidence": incident_analysis.get("confidence", 0.5),
        "explanation": incident_analysis.get("explanation", ""),
        "evidence": incident_analysis.get("supporting_factors", []),
        "createdAt": datetime.utcnow().isoformat(),
        "updatedAt": datetime.utcnow().isoformat()
    }
    
    # Validate with model
    incident = IncidentModel(**incident_data)
    incident_dict = incident_to_dict(incident)
    
    if mongo_connection.use_mock:
        # Mock mode
        _mock_incidents.append(incident_dict)
        return incident_dict["id"]
    
    # Real MongoDB
    collection = await _get_collection(INCIDENTS_COLLECTION)
    if collection is not None:
        await _ensure_indexes()
        try:
            await collection.insert_one(incident_dict)
            return incident_dict["id"]
        except DuplicateKeyError:
            # Update if exists
            await collection.update_one(
                {"id": incident_dict["id"]},
                {"$set": incident_dict}
            )
            return incident_dict["id"]
    
    # Fallback to mock
    _mock_incidents.append(incident_dict)
    return incident_dict["id"]


async def update_incident_status(incident_id: str, status: str) -> bool:
    """
    Update incident status
    
    Args:
        incident_id: Incident ID
        status: New status (new, triaging, dispatched, resolved, flagged)
    
    Returns:
        True if updated, False otherwise
    """
    update_data = {
        "status": status,
        "updatedAt": datetime.utcnow().isoformat()
    }
    
    if mongo_connection.use_mock:
        # Mock mode
        for incident in _mock_incidents:
            if incident.get("id") == incident_id:
                incident.update(update_data)
                return True
        return False
    
    # Real MongoDB
    collection = await _get_collection(INCIDENTS_COLLECTION)
    if collection is not None:
        result = await collection.update_one(
            {"id": incident_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    # Fallback to mock
    for incident in _mock_incidents:
        if incident.get("id") == incident_id:
            incident.update(update_data)
            return True
    return False


async def list_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 100,
    skip: int = 0
) -> List[Dict[str, Any]]:
    """
    List incidents with optional filters
    
    Args:
        status: Filter by status
        severity: Filter by severity
        limit: Maximum number of results
        skip: Number of results to skip
    
    Returns:
        List of incident dictionaries
    """
    query = {}
    if status:
        query["status"] = status
    if severity:
        query["severity"] = severity
    
    if mongo_connection.use_mock:
        # Mock mode
        results = _mock_incidents
        if query:
            results = [
                inc for inc in results
                if all(inc.get(k) == v for k, v in query.items())
            ]
        # Sort by createdAt descending
        results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
        return results[skip:skip + limit]
    
    # Real MongoDB
    collection = await _get_collection(INCIDENTS_COLLECTION)
    if collection is not None:
        try:
            # Ensure indexes with timeout
            await asyncio.wait_for(_ensure_indexes(), timeout=2.0)
        except asyncio.TimeoutError:
            print("[WARN] Index creation timeout, continuing without indexes")
        except Exception as e:
            print(f"[WARN] Index creation error: {e}")
        
        try:
            # Query with timeout
            cursor = collection.find(query).sort("createdAt", DESCENDING).skip(skip).limit(limit)
            results = await asyncio.wait_for(cursor.to_list(length=limit), timeout=5.0)
            # Convert ObjectId to string if present
            for result in results:
                if "_id" in result:
                    result["_id"] = str(result["_id"])
            return results
        except asyncio.TimeoutError:
            print("[WARN] MongoDB query timeout, falling back to mock")
            # Fall through to mock fallback
        except Exception as e:
            print(f"[WARN] MongoDB query error: {e}, falling back to mock")
            # Fall through to mock fallback
    
    # Fallback to mock
    results = _mock_incidents
    if query:
        results = [
            inc for inc in results
            if all(inc.get(k) == v for k, v in query.items())
        ]
    results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
    return results[skip:skip + limit]


async def get_incident_by_id(incident_id: str) -> Optional[Dict[str, Any]]:
    """
    Get incident by ID
    
    Args:
        incident_id: Incident ID
    
    Returns:
        Incident dictionary or None if not found
    """
    if mongo_connection.use_mock:
        # Mock mode
        for incident in _mock_incidents:
            if incident.get("id") == incident_id:
                return incident
        return None
    
    # Real MongoDB
    collection = await _get_collection(INCIDENTS_COLLECTION)
    if collection is not None:
        result = await collection.find_one({"id": incident_id})
        if result and "_id" in result:
            result["_id"] = str(result["_id"])
        return result
    
    # Fallback to mock
    for incident in _mock_incidents:
        if incident.get("id") == incident_id:
            return incident
    return None


# ============================================================================
# Decision Log Repository Functions
# ============================================================================

async def append_decision_log(entry: Dict[str, Any]) -> str:
    """
    Append a decision log entry
    
    Args:
        entry: Decision log entry dictionary
    
    Returns:
        Log entry ID (generated if not provided)
    """
    import uuid
    
    # Ensure required fields
    if "incidentId" not in entry:
        raise ValueError("incidentId is required")
    if "actor" not in entry:
        raise ValueError("actor is required")
    if "actionType" not in entry:
        raise ValueError("actionType is required")
    
    # Generate ID if not provided
    if "id" not in entry:
        entry["id"] = f"log_{uuid.uuid4().hex[:12]}"
    
    # Ensure timestamp
    if "createdAt" not in entry:
        entry["createdAt"] = datetime.utcnow().isoformat()
    
    # Validate with model
    log_entry = DecisionLogModel(**entry)
    log_dict = decision_log_to_dict(log_entry)
    
    if mongo_connection.use_mock:
        # Mock mode
        _mock_decision_logs.append(log_dict)
        return log_dict["id"]
    
    # Real MongoDB
    collection = await _get_collection(DECISION_LOGS_COLLECTION)
    if collection is not None:
        await _ensure_indexes()
        await collection.insert_one(log_dict)
        return log_dict["id"]
    
    # Fallback to mock
    _mock_decision_logs.append(log_dict)
    return log_dict["id"]


async def get_decision_logs_for_incident(
    incident_id: str,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Get decision logs for an incident
    
    Args:
        incident_id: Incident ID
        limit: Maximum number of results
    
    Returns:
        List of decision log dictionaries
    """
    if mongo_connection.use_mock:
        # Mock mode
        results = [
            log for log in _mock_decision_logs
            if log.get("incidentId") == incident_id
        ]
        results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
        return results[:limit]
    
    # Real MongoDB
    collection = await _get_collection(DECISION_LOGS_COLLECTION)
    if collection is not None:
        await _ensure_indexes()
        cursor = collection.find({"incidentId": incident_id}).sort("createdAt", DESCENDING).limit(limit)
        results = await cursor.to_list(length=limit)
        # Convert ObjectId to string if present
        for result in results:
            if "_id" in result:
                result["_id"] = str(result["_id"])
        return results
    
    # Fallback to mock
    results = [
        log for log in _mock_decision_logs
        if log.get("incidentId") == incident_id
    ]
    results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
    return results[:limit]


# ============================================================================
# Helper function to create decision log from DecisionBundle
# ============================================================================

async def create_decision_log_from_bundle(
    bundle: Dict[str, Any],
    raw_input: Dict[str, Any],
    actor: str = "system"
) -> str:
    """
    Create a decision log entry from a DecisionBundle
    
    Args:
        bundle: DecisionBundle dictionary
        raw_input: Raw input data
        actor: Actor identifier (default: "system")
    
    Returns:
        Log entry ID
    """
    from src.db.hash_utils import hash_decision_bundle_input, hash_decision_bundle_output
    
    # Generate hashes
    input_hash = hash_decision_bundle_input(
        signals=raw_input.get("signals", []),
        image_base64=raw_input.get("image_base64"),
        sensor=raw_input.get("sensor"),
        location=raw_input.get("location")
    )
    output_hash = hash_decision_bundle_output(bundle)
    
    # Extract model metadata from bundle
    meta = bundle.get("meta", {})
    models_used = meta.get("models_used", [])
    
    # Determine action type from recommendedAction
    recommended_action = bundle.get("recommendedAction", "")
    action_type_map = {
        "dispatch_responder": "dispatch",
        "freeze_donation_flow": "freeze",
        "request_more_evidence": "request_evidence",
        "monitor_only": "ai_inference"
    }
    action_type = action_type_map.get(recommended_action, "ai_inference")
    
    log_entry = {
        "incidentId": bundle.get("incident_id"),
        "actor": actor,
        "actionType": action_type,
        "modelMeta": {
            "models_used": models_used,
            "prompt_version": meta.get("prompt_version"),
            "latency_ms": meta.get("latency_ms")
        },
        "prompt_version": meta.get("prompt_version"),
        "input_hash": input_hash,
        "output_hash": output_hash,
        "details": {
            "recommendedAction": recommended_action,
            "consensus": bundle.get("consensus", {}),
            "incidentAnalysis": bundle.get("incidentAnalysis", {})
        }
    }
    
    return await append_decision_log(log_entry)

