"""
MongoDB Collection Definitions and Data Models
Defines structure for incidents, decision_logs, and responders collections
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class IncidentStatus(str, Enum):
    """Incident status values"""
    NEW = "new"
    TRIAGING = "triaging"
    DISPATCHED = "dispatched"
    RESOLVED = "resolved"
    FLAGGED = "flagged"


class ActionType(str, Enum):
    """Decision log action types"""
    AI_INFERENCE = "ai_inference"
    DISPATCH = "dispatch"
    FREEZE = "freeze"
    REQUEST_EVIDENCE = "request_evidence"


class IncidentModel(BaseModel):
    """Incident data model"""
    id: str = Field(..., description="Unique incident identifier")
    title: str = Field(..., description="Incident title")
    location: Optional[Dict[str, Any]] = Field(None, description="Location data (lat, lng, label)")
    status: IncidentStatus = Field(IncidentStatus.NEW, description="Current status")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    priorityScore: float = Field(..., ge=0, le=100, description="Priority score 0-100")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level 0-1")
    explanation: str = Field(..., description="Explanation of the incident")
    evidence: List[Dict[str, Any]] = Field(default_factory=list, description="Evidence items")
    createdAt: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updatedAt: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DecisionLogModel(BaseModel):
    """Decision log entry data model"""
    incidentId: str = Field(..., description="Associated incident ID")
    actor: str = Field(..., description="Actor: 'system' or userId")
    actionType: ActionType = Field(..., description="Type of action taken")
    modelMeta: Optional[Dict[str, Any]] = Field(None, description="Model metadata (model name, version, etc.)")
    prompt_version: Optional[str] = Field(None, description="Prompt version used")
    input_hash: Optional[str] = Field(None, description="Hash of input data")
    output_hash: Optional[str] = Field(None, description="Hash of output data")
    createdAt: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ResponderModel(BaseModel):
    """Responder data model"""
    id: str = Field(..., description="Unique responder identifier")
    name: str = Field(..., description="Responder name")
    role: str = Field(..., description="Responder role")
    status: str = Field(default="available", description="Current status")
    location: Optional[Dict[str, Any]] = Field(None, description="Current location")
    createdAt: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updatedAt: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Collection names
INCIDENTS_COLLECTION = "incidents"
DECISION_LOGS_COLLECTION = "decision_logs"
RESPONDERS_COLLECTION = "responders"


def incident_to_dict(incident: IncidentModel) -> Dict[str, Any]:
    """Convert IncidentModel to dict for MongoDB"""
    data = incident.dict()
    # Convert datetime to ISO string
    if isinstance(data.get("createdAt"), datetime):
        data["createdAt"] = data["createdAt"].isoformat()
    if isinstance(data.get("updatedAt"), datetime):
        data["updatedAt"] = data["updatedAt"].isoformat()
    return data


def decision_log_to_dict(log_entry: DecisionLogModel) -> Dict[str, Any]:
    """Convert DecisionLogModel to dict for MongoDB"""
    data = log_entry.dict()
    # Convert datetime to ISO string
    if isinstance(data.get("createdAt"), datetime):
        data["createdAt"] = data["createdAt"].isoformat()
    return data


def responder_to_dict(responder: ResponderModel) -> Dict[str, Any]:
    """Convert ResponderModel to dict for MongoDB"""
    data = responder.dict()
    # Convert datetime to ISO string
    if isinstance(data.get("createdAt"), datetime):
        data["createdAt"] = data["createdAt"].isoformat()
    if isinstance(data.get("updatedAt"), datetime):
        data["updatedAt"] = data["updatedAt"].isoformat()
    return data

