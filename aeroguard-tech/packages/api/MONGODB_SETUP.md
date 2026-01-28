# MongoDB Setup Implementation

## ✅ Collections Created

### 1. Time-Series Collection: `signals_ts`
- **Time Field:** `timestamp`
- **Meta Field:** `meta`
- **Granularity:** seconds
- **Purpose:** Optimized storage for time-series signal data

### 2. Raw Signals Collection: `signals`
- **TTL Index:** 24 hours expiration
- **Index Field:** `timestamp`
- **Purpose:** Temporary storage for raw signals (auto-expires after 24h)

### 3. Decisions Collection: `decisions`
- **TTL Index:** 90 days expiration
- **Index Field:** `created_at`
- **Additional Indexes:**
  - `priority_score` (DESCENDING)
  - `conflict_score` (DESCENDING)

### 4. Incidents Collection: `incidents`
- **Indexes:**
  - `incident_id` (ASCENDING, UNIQUE)
  - `priority_score` (DESCENDING)
  - `conflict_score` (DESCENDING)

### 5. Audit Collection: `audit`
- **Indexes:**
  - `audit_id` (ASCENDING, UNIQUE)
  - `timestamp` (DESCENDING)

## Health Endpoint

**Endpoint:** `GET /health/db`

**Response Format:**
```json
{
  "status": "connected",
  "database": "aeroguard",
  "collections": {
    "signals_ts": {
      "count": 150,
      "size": 1024000,
      "indexes": [
        {
          "name": "_id_",
          "keys": {"_id": 1},
          "unique": false
        },
        {
          "name": "idx_timestamp_desc",
          "keys": {"timestamp": -1},
          "unique": false
        }
      ],
      "index_count": 2
    },
    "signals": {
      "count": 50,
      "size": 512000,
      "indexes": [
        {
          "name": "ttl_timestamp",
          "keys": {"timestamp": 1},
          "unique": false,
          "ttl_seconds": 86400
        }
      ],
      "index_count": 1
    },
    "incidents": {
      "count": 25,
      "indexes": [
        {
          "name": "idx_incident_id_unique",
          "keys": {"incident_id": 1},
          "unique": true
        },
        {
          "name": "idx_priority_score_normal",
          "keys": {"priority_score": -1},
          "unique": false
        },
        {
          "name": "idx_conflict_score_normal",
          "keys": {"conflict_score": -1},
          "unique": false
        }
      ]
    },
    "decisions": {
      "count": 100,
      "indexes": [
        {
          "name": "ttl_created_at",
          "keys": {"created_at": 1},
          "ttl_seconds": 7776000
        },
        {
          "name": "idx_priority_score_normal",
          "keys": {"priority_score": -1},
          "unique": false
        },
        {
          "name": "idx_conflict_score_normal",
          "keys": {"conflict_score": -1},
          "unique": false
        }
      ]
    },
    "audit": {
      "count": 500,
      "indexes": [
        {
          "name": "idx_audit_id_unique",
          "keys": {"audit_id": 1},
          "unique": true
        },
        {
          "name": "idx_timestamp_normal",
          "keys": {"timestamp": -1},
          "unique": false
        }
      ]
    }
  },
  "total_collections": 5,
  "indexes": {
    "signals_ts": [...],
    "signals": [...],
    "incidents": [...],
    "decisions": [...],
    "audit": [...]
  }
}
```

## Implementation Details

### Time-Series Collection
- Created with `create_collection()` using `timeseries` option
- Time field: `timestamp`
- Meta field: `meta` (contains signal_id, signal_type, source)
- Automatic index on timestamp for efficient queries

### TTL Indexes
- Signals: 24 hours (86400 seconds)
- Decisions: 90 days (7776000 seconds)
- Automatic cleanup by MongoDB

### Indexes
- **Unique indexes:** `incident_id`, `audit_id`
- **Performance indexes:** `priority_score`, `conflict_score` (DESCENDING for sorting)
- **Time indexes:** `timestamp`, `created_at` (for TTL and queries)

## Usage

### Check Database Health
```bash
curl http://localhost:8000/health/db
```

### Insert Signal (auto-inserts to both collections)
```python
await mongodb_service.insert_signal({
    "signal_id": "sig_001",
    "signal_type": "market",
    "value": 0.8,
    "source": "feed_v1"
})
# Inserts to:
# 1. signals (with TTL)
# 2. signals_ts (time-series)
```

### Insert Incident
```python
await mongodb_service.insert_incident({
    "incident_id": "inc_001",
    "priority_score": 85,
    "conflict_score": 0.3
})
```

### Insert Audit Record
```python
await mongodb_service.insert_audit_record({
    "audit_id": "audit_001",
    "action_type": "triage_response",
    "timestamp": "2024-01-24T10:00:00Z"
})
```

## Mock Mode

In mock mode, all collections are represented as in-memory lists:
- `_mock_data["signals_ts"]`
- `_mock_data["incidents"]`
- `_mock_data["decisions"]`
- `_mock_data["audit"]`

Health endpoint returns mock structure showing available collections.

