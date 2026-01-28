# MongoDB Persistence Layer

## Overview

This module provides a clean persistence layer for MongoDB with:
- Connection singleton
- Data models (Pydantic)
- Repository functions
- Hashing utilities

## Files

### 1. `mongo.py` - Connection Singleton
- `MongoConnection`: Singleton connection manager
- `get_db()`: Get database instance
- `connect()`: Connect to MongoDB
- `disconnect()`: Disconnect from MongoDB
- `health_check()`: Check connection health

### 2. `collections.py` - Data Models
- `IncidentModel`: Incident data model
- `DecisionLogModel`: Decision log entry model
- `ResponderModel`: Responder model
- Collection name constants

### 3. `hash_utils.py` - Hashing Utilities
- `hash_data()`: Generic SHA256 hashing
- `hash_decision_bundle_input()`: Hash input data
- `hash_decision_bundle_output()`: Hash output data
- `hash_incident_data()`: Hash incident data

### 4. `repository.py` - Repository Functions
- Incident operations
- Decision log operations
- Helper functions

## Data Models

### Incident

```python
{
    "id": str,                    # Unique identifier
    "title": str,                 # Incident title
    "location": dict,             # Optional location data
    "status": str,                # new, triaging, dispatched, resolved, flagged
    "severity": str,              # low, medium, high, critical
    "priorityScore": float,       # 0-100
    "confidence": float,          # 0-1
    "explanation": str,           # Explanation text
    "evidence": [dict, ...],      # Evidence items
    "createdAt": datetime,        # Creation timestamp
    "updatedAt": datetime         # Last update timestamp
}
```

### Decision Log

```python
{
    "id": str,                    # Unique identifier (auto-generated)
    "incidentId": str,            # Associated incident ID
    "actor": str,                 # "system" or userId
    "actionType": str,            # ai_inference, dispatch, freeze, request_evidence
    "modelMeta": dict,            # Optional model metadata
    "prompt_version": str,         # Optional prompt version
    "input_hash": str,            # Hash of input data
    "output_hash": str,            # Hash of output data
    "createdAt": datetime,        # Creation timestamp
    "details": dict               # Optional additional details
}
```

## Repository Functions

### Incident Operations

```python
from src.db import (
    create_incident_from_decision_bundle,
    update_incident_status,
    list_incidents,
    get_incident_by_id
)

# Create incident from DecisionBundle
incident_id = await create_incident_from_decision_bundle(bundle, raw_input)

# Update status
success = await update_incident_status("inc_001", "triaging")

# List incidents
incidents = await list_incidents(status="new", limit=100)

# Get by ID
incident = await get_incident_by_id("inc_001")
```

### Decision Log Operations

```python
from src.db import (
    append_decision_log,
    get_decision_logs_for_incident,
    create_decision_log_from_bundle
)

# Append log entry
log_id = await append_decision_log({
    "incidentId": "inc_001",
    "actor": "system",
    "actionType": "ai_inference",
    "modelMeta": {...},
    "input_hash": "...",
    "output_hash": "..."
})

# Get logs for incident
logs = await get_decision_logs_for_incident("inc_001")

# Create log from DecisionBundle (with automatic hashing)
log_id = await create_decision_log_from_bundle(bundle, raw_input, actor="system")
```

## Hashing Utilities

```python
from src.db import (
    hash_data,
    hash_decision_bundle_input,
    hash_decision_bundle_output
)

# Generic hashing
hash_value = hash_data({"key": "value"})

# Input hashing
input_hash = hash_decision_bundle_input(
    signals=[...],
    image_base64="...",
    sensor={...},
    location={...}
)

# Output hashing
output_hash = hash_decision_bundle_output(bundle)
```

## Usage Example

```python
from src.db import (
    connect,
    disconnect,
    create_incident_from_decision_bundle,
    create_decision_log_from_bundle,
    update_incident_status
)
from src.ai.orchestrator import generate_decision_bundle

# Connect
await connect()

# Generate DecisionBundle
bundle = await generate_decision_bundle(
    incident_id="inc_001",
    signals=[...],
    image_base64="..."
)

raw_input = {
    "signals": [...],
    "image_base64": "..."
}

# Create incident
incident_id = await create_incident_from_decision_bundle(bundle, raw_input)

# Create decision log
log_id = await create_decision_log_from_bundle(bundle, raw_input, actor="system")

# Update status
await update_incident_status(incident_id, "triaging")

# Disconnect
await disconnect()
```

## Mock Mode

If `MONGODB_URI` is not set or `USE_MOCK_MONGODB=true`, the repository uses in-memory storage:
- Data is stored in module-level lists
- All functions work the same way
- No MongoDB connection required
- Useful for development and testing

## Indexes

The repository automatically creates indexes on:
- **incidents**: `id` (unique), `status`, `severity`, `priorityScore`, `createdAt`
- **decision_logs**: `incidentId`, `actor`, `actionType`, `createdAt`, `input_hash`, `output_hash`
- **responders**: `id` (unique), `status`

## Testing

Run the test script:

```bash
cd packages/api
python src/db/_test_repository.py
```

## Configuration

Uses configuration from `config.py`:
- `MONGODB_URI`: MongoDB connection string
- `MONGODB_DB`: Database name (default: "aeroguard")
- `USE_MOCK_MONGODB`: Enable mock mode

