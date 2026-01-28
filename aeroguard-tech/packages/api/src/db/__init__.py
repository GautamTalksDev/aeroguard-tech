"""
MongoDB Persistence Layer
Provides connection, collections, repository functions, and hashing utilities
"""
from .mongo import (
    MongoConnection,
    mongo_connection,
    get_db,
    connect,
    disconnect,
    health_check
)
from .db_models import (
    IncidentModel,
    DecisionLogModel,
    ResponderModel,
    IncidentStatus,
    ActionType,
    INCIDENTS_COLLECTION,
    DECISION_LOGS_COLLECTION,
    RESPONDERS_COLLECTION
)
from .repository import (
    create_incident_from_decision_bundle,
    update_incident_status,
    append_decision_log,
    list_incidents,
    get_incident_by_id,
    get_decision_logs_for_incident,
    create_decision_log_from_bundle
)
from .hash_utils import (
    hash_data,
    hash_decision_bundle_input,
    hash_decision_bundle_output,
    hash_incident_data
)

__all__ = [
    # Connection
    'MongoConnection',
    'mongo_connection',
    'get_db',
    'connect',
    'disconnect',
    'health_check',
    # Models
    'IncidentModel',
    'DecisionLogModel',
    'ResponderModel',
    'IncidentStatus',
    'ActionType',
    # Collections
    'INCIDENTS_COLLECTION',
    'DECISION_LOGS_COLLECTION',
    'RESPONDERS_COLLECTION',
    # Repository functions
    'create_incident_from_decision_bundle',
    'update_incident_status',
    'append_decision_log',
    'list_incidents',
    'get_incident_by_id',
    'get_decision_logs_for_incident',
    'create_decision_log_from_bundle',
    # Hash utilities
    'hash_data',
    'hash_decision_bundle_input',
    'hash_decision_bundle_output',
    'hash_incident_data'
]

