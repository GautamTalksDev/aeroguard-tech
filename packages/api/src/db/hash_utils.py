"""
Hashing utilities for input/output hashing
Used for tracking decision log entries and detecting duplicates
"""
import hashlib
import json
from typing import Any, Dict, Optional


def hash_data(data: Any) -> str:
    """
    Generate SHA256 hash of data
    
    Args:
        data: Data to hash (dict, list, str, etc.)
    
    Returns:
        Hex digest of SHA256 hash
    """
    if isinstance(data, (dict, list)):
        # Sort keys for consistent hashing
        json_str = json.dumps(data, sort_keys=True, ensure_ascii=False)
    elif isinstance(data, str):
        json_str = data
    else:
        json_str = str(data)
    
    return hashlib.sha256(json_str.encode('utf-8')).hexdigest()


def hash_decision_bundle_input(
    signals: list,
    image_base64: Optional[str] = None,
    sensor: Optional[Dict] = None,
    location: Optional[Dict] = None
) -> str:
    """
    Generate hash of decision bundle input
    
    Args:
        signals: List of signal dictionaries
        image_base64: Optional base64 image
        sensor: Optional sensor data
        location: Optional location data
    
    Returns:
        Hex digest of input hash
    """
    input_data = {
        "signals": signals,
        "has_image": image_base64 is not None,
        "sensor": sensor or {},
        "location": location or {}
    }
    
    # If image present, include a hash of it (not full data)
    if image_base64:
        # Hash just the first 100 chars of base64 to avoid huge hashes
        image_hash = hashlib.sha256(image_base64[:100].encode('utf-8')).hexdigest()[:16]
        input_data["image_hash"] = image_hash
    
    return hash_data(input_data)


def hash_decision_bundle_output(bundle: Dict[str, Any]) -> str:
    """
    Generate hash of decision bundle output
    
    Args:
        bundle: DecisionBundle dictionary
    
    Returns:
        Hex digest of output hash
    """
    # Extract key fields for hashing (exclude timestamps and IDs)
    output_data = {
        "incidentAnalysis": bundle.get("incidentAnalysis", {}),
        "recommendedAction": bundle.get("recommendedAction"),
        "consensus": bundle.get("consensus", {}),
        "voice": bundle.get("voice", {})
    }
    
    return hash_data(output_data)


def hash_incident_data(incident: Dict[str, Any]) -> str:
    """
    Generate hash of incident data (excluding timestamps and IDs)
    
    Args:
        incident: Incident dictionary
    
    Returns:
        Hex digest of incident hash
    """
    # Extract key fields for hashing
    incident_data = {
        "title": incident.get("title"),
        "severity": incident.get("severity"),
        "priorityScore": incident.get("priorityScore"),
        "confidence": incident.get("confidence"),
        "explanation": incident.get("explanation"),
        "location": incident.get("location", {})
    }
    
    return hash_data(incident_data)

