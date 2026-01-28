# AeroGuard AI Orchestrator Implementation Plan

## Repository Analysis Summary

### Backend Framework
- **Framework**: Python FastAPI (not Node/Express or Next.js)
- **Location**: `packages/api/`
- **Entry Point**: `packages/api/main.py`
- **Port**: 8000
- **Dependencies**: See `packages/api/requirements.txt`

### Existing API Endpoints

#### Current Routers (in `packages/api/routers/`):
1. **`decisions.py`** - `/api/v1/decisions/*`
   - `POST /analyze` - Analyze decisions with competing signals
   - `GET /recent` - Get recent decisions
   - `GET /{decision_id}/explanation` - Get decision explanation

2. **`incidents.py`** - `/api/v1/incidents/*`
   - `GET /` - List incidents (with filtering, sorting, pagination)
   - `GET /{incident_id}` - Get incident by ID
   - `GET /{incident_id}/similar` - Vector search for similar incidents
   - `POST /` - Create new incident
   - `PATCH /{incident_id}/status` - Update incident status

3. **`triage.py`** - `/api/v1/triage/*`
   - `POST /signal/ingest` - Ingest time-series signal
   - `POST /triage/request` - Process triage request with competing signals
   - `POST /function-call` - Handle Gemini function calls (freeze, escalate, request_evidence, link_incidents)
   - `GET /schemas/{schema_name}` - Get schema definition
   - `GET /schemas/{schema_name}/example` - Get schema example

4. **`signals.py`** - `/api/v1/signals/*`
   - Signal management endpoints

5. **`audit.py`** - `/api/v1/audit/*`
   - `GET /` - Get audit records (with filtering)
   - `GET /{audit_id}` - Get specific audit record

6. **`auth.py`** - `/api/v1/auth/*`
   - `POST /verify-badge` - Verify Solana badge ownership
   - `POST /check-action-auth` - Check action authorization

7. **`solana_badges.py`** - `/api/v1/solana/*`
   - Solana badge operations

8. **`websocket.py`** - `/ws`
   - WebSocket endpoint for real-time updates

9. **`seed.py`** - `/api/v1/seed/*`
   - `POST /incidents` - Seed incidents

### MongoDB Integration Status

**Service**: `packages/api/services/mongodb_service.py`

**Collections**:
- `incidents` - Incident records (unique index on `incident_id`)
- `signals` - Raw signals (TTL: 24 hours)
- `signals_ts` - Time-series signals collection
- `decisions` - Decision records (TTL: 90 days)
- `audit` - Audit records (unique index on `audit_id`)
- `vector_signals` - Vector search collection

**Status**: ✅ Fully integrated with:
- Mock mode fallback (in-memory when MongoDB unavailable)
- Vector search support
- Change streams for real-time updates
- TTL indexes for automatic cleanup
- Aggressive timeouts for fast fallback

**Missing**: `decision_log` collection (needs to be added)

### Frontend Routing

**Framework**: React + TypeScript + Vite

**Routes** (in `packages/dashboard/src/App.tsx`):
- `/` → `SOCDashboard` component (`packages/dashboard/src/components/soc/SOCDashboard.tsx`)
- `/internal/engine-console` → `EngineConsole` component

**SOC Dashboard Location**: 
- Main component: `packages/dashboard/src/components/soc/SOCDashboard.tsx`
- Sub-components:
  - `IncidentFeed.tsx` - Left panel (incident list)
  - `IncidentMap.tsx` - Center panel (map visualization)
  - `IncidentDetailPanel.tsx` - Right panel (incident details)

**API Client**: `packages/dashboard/src/lib/api.ts`

### AI Integrations

#### Gemini AI
- **Service**: `packages/api/services/gemini_service.py`
- **Status**: ✅ Integrated
- **Features**:
  - Text analysis (`analyze_decisions`)
  - Function calling (freeze, escalate, request_evidence, link_incidents)
  - Strict JSON schema validation
  - Multimodal support (ready, not fully utilized)
- **Configuration**: `GEMINI_API_KEY` env var, `USE_MOCK_GEMINI` for mock mode

#### Solana
- **Service**: `packages/api/services/solana_service.py`
- **Status**: ✅ Integrated
- **Features**:
  - Compressed NFT badges
  - Transfer hooks
  - Blink demo cards
- **Configuration**: `SOLANA_RPC_URL`, `USE_MOCK_SOLANA` for mock mode

#### ElevenLabs
- **Status**: ❌ **NOT FOUND** - No integration exists
- **Action Required**: New service needs to be created

### Current Schema System

**Location**: `packages/api/schemas/schemas.py`

**Existing Schemas**:
1. `SignalIngest` - Time-series event signal
2. `TriageRequest` - Bundle of competing signals
3. `TriageResponse` - Triage analysis response
4. `GeminiFunctionCalls` - Function call structure
5. `AuditRecord` - Audit log structure

**Missing**: `DecisionBundle` schema (needs to be created)

---

## Implementation Plan

### 1. AI Orchestrator Service

**Purpose**: Route AI tasks to appropriate providers:
- **OpenRouter** → Text-based tasks (analysis, reasoning, summarization)
- **Gemini** → Multimodal triage (text + images, complex reasoning)

**New File**: `packages/api/services/ai_orchestrator_service.py`

**Key Features**:
- Provider selection logic (OpenRouter vs Gemini)
- Task routing based on input type (text-only vs multimodal)
- Fallback mechanisms
- Cost/performance optimization
- Unified interface for all AI operations

**Dependencies to Add**:
```python
# Add to packages/api/requirements.txt
openai>=1.0.0  # For OpenRouter compatibility
```

**Environment Variables**:
```bash
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet  # or preferred model
USE_MOCK_OPENROUTER=false
```

**Methods**:
```python
class AIOrchestratorService:
    async def route_task(
        self,
        task_type: str,  # "text_analysis", "multimodal_triage", "reasoning"
        input_data: Dict[str, Any],
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Route task to appropriate AI provider"""
        
    async def text_analysis(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Use OpenRouter for text tasks"""
        
    async def multimodal_triage(
        self,
        signals: List[Dict[str, Any]],
        images: Optional[List[bytes]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Use Gemini for multimodal triage"""
```

**Integration Points**:
- Update `packages/api/services/triage_agent.py` to use orchestrator
- Update `packages/api/services/gemini_service.py` to be called via orchestrator
- Update `packages/api/main.py` to initialize orchestrator service

---

### 2. DecisionBundle JSON Schema

**Purpose**: Strict schema for decision bundles that will be persisted and used for UI actions

**New Schema File**: `packages/api/schemas/decision_bundle_schema.py`

**Schema Structure**:
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "title": "DecisionBundle",
  "description": "Complete decision bundle with system recommendation and action gates",
  "required": [
    "bundle_id",
    "incident_id",
    "timestamp",
    "system_recommendation",
    "decision_log",
    "action_gates",
    "evidence_requests"
  ],
  "properties": {
    "bundle_id": {
      "type": "string",
      "pattern": "^bundle_[a-zA-Z0-9_-]+$",
      "description": "Unique identifier for the decision bundle"
    },
    "incident_id": {
      "type": "string",
      "description": "Associated incident ID"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp"
    },
    "system_recommendation": {
      "type": "object",
      "required": ["action", "confidence", "reasoning", "priority"],
      "properties": {
        "action": {
          "type": "string",
          "enum": ["dispatch", "freeze", "request_evidence", "escalate", "monitor"]
        },
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "reasoning": {"type": "string"},
        "priority": {
          "type": "string",
          "enum": ["low", "medium", "high", "critical"]
        },
        "estimated_impact": {"type": "string"},
        "risk_factors": {
          "type": "array",
          "items": {"type": "string"}
        }
      }
    },
    "decision_log": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["log_id", "timestamp", "decision", "actor", "reasoning"],
        "properties": {
          "log_id": {"type": "string"},
          "timestamp": {"type": "string", "format": "date-time"},
          "decision": {
            "type": "string",
            "enum": ["dispatch", "freeze", "request_evidence", "escalate", "monitor", "override"]
          },
          "actor": {
            "type": "object",
            "required": ["actor_id", "actor_type"],
            "properties": {
              "actor_id": {"type": "string"},
              "actor_type": {
                "type": "string",
                "enum": ["system", "analyst", "ai_orchestrator"]
              },
              "wallet_address": {"type": "string"}
            }
          },
          "reasoning": {"type": "string"},
          "confidence": {"type": "number", "minimum": 0, "maximum": 1},
          "metadata": {"type": "object"}
        }
      }
    },
    "action_gates": {
      "type": "object",
      "properties": {
        "dispatch": {
          "type": "object",
          "required": ["enabled", "badge_required"],
          "properties": {
            "enabled": {"type": "boolean"},
            "badge_required": {"type": "boolean"},
            "badge_type": {"type": "string"},
            "conditions": {"type": "array", "items": {"type": "string"}}
          }
        },
        "freeze": {
          "type": "object",
          "required": ["enabled", "badge_required"],
          "properties": {
            "enabled": {"type": "boolean"},
            "badge_required": {"type": "boolean"},
            "badge_type": {"type": "string"},
            "max_duration_seconds": {"type": "number"}
          }
        },
        "request_evidence": {
          "type": "object",
          "required": ["enabled"],
          "properties": {
            "enabled": {"type": "boolean"},
            "max_requests": {"type": "number"}
          }
        },
        "escalate": {
          "type": "object",
          "required": ["enabled", "badge_required"],
          "properties": {
            "enabled": {"type": "boolean"},
            "badge_required": {"type": "boolean"},
            "badge_type": {"type": "string"},
            "min_severity": {"type": "string"}
          }
        }
      }
    },
    "evidence_requests": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["request_id", "evidence_type", "priority", "status"],
        "properties": {
          "request_id": {"type": "string"},
          "evidence_type": {"type": "string"},
          "priority": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
          "status": {"type": "string", "enum": ["pending", "fulfilled", "expired"]},
          "requested_at": {"type": "string", "format": "date-time"},
          "fulfilled_at": {"type": "string", "format": "date-time"},
          "metadata": {"type": "object"}
        }
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "ai_provider": {"type": "string"},
        "model_version": {"type": "string"},
        "processing_time_ms": {"type": "number"},
        "cost_estimate": {"type": "number"}
      }
    }
  },
  "additionalProperties": False
}
```

**Validation**: Add to `packages/api/schemas/validator.py`
```python
def validate_decision_bundle(bundle: Dict[str, Any]) -> None:
    """Validate DecisionBundle against strict schema"""
```

**Registration**: Add to `packages/api/schemas/schemas.py`:
```python
DECISION_BUNDLE_SCHEMA = {...}
DECISION_BUNDLE_EXAMPLE = {...}
SCHEMA_REGISTRY["DecisionBundle"] = DECISION_BUNDLE_SCHEMA
EXAMPLE_REGISTRY["DecisionBundle"] = DECISION_BUNDLE_EXAMPLE
```

---

### 3. MongoDB Persistence (Incidents + Decision Log)

**New Collection**: `decision_log`

**Updates to `packages/api/services/mongodb_service.py`**:

1. **Add `decision_log` collection initialization**:
```python
# In initialize_collections()
await self._create_collection_with_indexes("decision_log", [
    ("bundle_id", ASCENDING, True),  # Unique index
    ("incident_id", ASCENDING, False),
    ("timestamp", DESCENDING, False),
    ("system_recommendation.action", ASCENDING, False)
])
```

2. **Add mock data storage**:
```python
# In __init__()
self._mock_data = {
    ...
    "decision_log": []
}
```

3. **Add methods**:
```python
async def insert_decision_bundle(self, bundle: Dict[str, Any]) -> str:
    """Insert decision bundle into decision_log collection"""
    
async def get_decision_bundle(self, bundle_id: str) -> Optional[Dict[str, Any]]:
    """Get decision bundle by ID"""
    
async def get_decision_bundles_for_incident(
    self,
    incident_id: str,
    limit: int = 50
) -> List[Dict[str, Any]]:
    """Get all decision bundles for an incident, sorted by timestamp"""
    
async def update_decision_bundle(
    self,
    bundle_id: str,
    updates: Dict[str, Any]
) -> bool:
    """Update decision bundle (e.g., add new log entry)"""
    
async def append_decision_log_entry(
    self,
    bundle_id: str,
    log_entry: Dict[str, Any]
) -> bool:
    """Append a new entry to decision_log array within a bundle"""
```

4. **Update `incidents` collection**:
   - Add `decision_bundle_id` field to link incidents to their latest decision bundle
   - Add index on `decision_bundle_id` for reverse lookups

---

### 4. API Endpoints for UI Actions

**New Router**: `packages/api/routers/decision_bundles.py`

**Endpoints**:

#### 4.1 Create/Update Decision Bundle
```python
@router.post("/")
async def create_decision_bundle(
    bundle: Dict[str, Any] = Body(...),
    wallet_address: Optional[str] = Body(None)
):
    """
    Create a new decision bundle for an incident
    Validates against DecisionBundle schema
    """
    # Validate schema
    # Check action gates (badge requirements)
    # Insert into MongoDB
    # Return bundle with bundle_id
```

#### 4.2 Dispatch Action
```python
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
    # Get bundle
    # Verify badge if required
    # Check action gate enabled
    # Append log entry
    # Update incident status
    # Return updated bundle
```

#### 4.3 Freeze Action
```python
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
    # Get bundle
    # Verify badge
    # Check freeze gate enabled
    # Validate duration
    # Append log entry
    # Update incident status
    # Return updated bundle
```

#### 4.4 Request Evidence
```python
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
    # Get bundle
    # Validate evidence_types
    # Append log entry
    # Add to evidence_requests
    # Update bundle
    # Return updated bundle
```

#### 4.5 Get Decision Bundles
```python
@router.get("/incident/{incident_id}")
async def get_decision_bundles_for_incident(
    incident_id: str,
    limit: int = Query(50, ge=1, le=100)
):
    """Get all decision bundles for an incident"""
    
@router.get("/{bundle_id}")
async def get_decision_bundle(bundle_id: str):
    """Get specific decision bundle"""
```

#### 4.6 Get Decision Log
```python
@router.get("/{bundle_id}/log")
async def get_decision_log(bundle_id: str):
    """Get decision log entries for a bundle"""
```

**Router Registration**: Add to `packages/api/main.py`:
```python
from routers import decision_bundles
app.include_router(decision_bundles.router, prefix="/api/v1/decision-bundles", tags=["decision-bundles"])
```

**Badge Integration**: Use existing `middleware/badge_auth.py` for badge verification

---

### 5. UI Upgrades

#### 5.1 System Recommendation Component

**New File**: `packages/dashboard/src/components/soc/SystemRecommendation.tsx`

**Features**:
- Display system recommendation (action, confidence, reasoning)
- Visual confidence indicator (progress bar, color-coded)
- Priority badge
- Risk factors list
- Estimated impact
- "View Full Analysis" button

**Integration**: Add to `IncidentDetailPanel.tsx`

#### 5.2 Gated Actions Component

**New File**: `packages/dashboard/src/components/soc/GatedActions.tsx`

**Features**:
- Action buttons (Dispatch, Freeze, Request Evidence, Escalate)
- Badge verification UI (show badge status, wallet connection)
- Disabled states based on action gates
- Confirmation dialogs for critical actions
- Loading states during API calls
- Error handling and user feedback

**Actions**:
- **Dispatch**: Button with badge check, confirmation dialog
- **Freeze**: Button with duration input, badge check, reason input
- **Request Evidence**: Button with evidence type selector, priority selector
- **Escalate**: Button with severity selector, badge check

**Integration**: Add to `IncidentDetailPanel.tsx`, replace existing `AnalystActions` component

#### 5.3 Decision Log Viewer

**New File**: `packages/dashboard/src/components/soc/DecisionLogViewer.tsx`

**Features**:
- Timeline view of decision log entries
- Filter by actor type (system, analyst, AI)
- Search/filter by decision type
- Expandable entries showing full reasoning
- Color-coded by decision type
- Timestamp formatting
- Badge verification indicators
- Pagination for long logs

**Integration**: Add as new tab/section in `IncidentDetailPanel.tsx`

#### 5.4 API Client Updates

**Update**: `packages/dashboard/src/lib/api.ts`

**New Functions**:
```typescript
export async function createDecisionBundle(
  incidentId: string,
  bundle: any
): Promise<DecisionBundle>

export async function dispatchIncident(
  bundleId: string,
  walletAddress: string,
  overrideReason?: string
): Promise<DecisionBundle>

export async function freezeIncident(
  bundleId: string,
  durationSeconds: number,
  walletAddress: string,
  reason: string
): Promise<DecisionBundle>

export async function requestEvidence(
  bundleId: string,
  evidenceTypes: string[],
  priority: string,
  walletAddress?: string
): Promise<DecisionBundle>

export async function getDecisionBundlesForIncident(
  incidentId: string,
  limit?: number
): Promise<DecisionBundle[]>

export async function getDecisionBundle(
  bundleId: string
): Promise<DecisionBundle>

export async function getDecisionLog(
  bundleId: string
): Promise<DecisionLogEntry[]>
```

**Type Definitions**: Add to `packages/dashboard/src/types/soc.ts`:
```typescript
export interface DecisionBundle {
  bundle_id: string
  incident_id: string
  timestamp: string
  system_recommendation: SystemRecommendation
  decision_log: DecisionLogEntry[]
  action_gates: ActionGates
  evidence_requests: EvidenceRequest[]
  metadata?: any
}

export interface SystemRecommendation {
  action: 'dispatch' | 'freeze' | 'request_evidence' | 'escalate' | 'monitor'
  confidence: number
  reasoning: string
  priority: 'low' | 'medium' | 'high' | 'critical'
  estimated_impact?: string
  risk_factors?: string[]
}

export interface DecisionLogEntry {
  log_id: string
  timestamp: string
  decision: string
  actor: {
    actor_id: string
    actor_type: 'system' | 'analyst' | 'ai_orchestrator'
    wallet_address?: string
  }
  reasoning: string
  confidence?: number
  metadata?: any
}

export interface ActionGates {
  dispatch: ActionGate
  freeze: ActionGate
  request_evidence: ActionGate
  escalate: ActionGate
}

export interface ActionGate {
  enabled: boolean
  badge_required: boolean
  badge_type?: string
  [key: string]: any
}

export interface EvidenceRequest {
  request_id: string
  evidence_type: string
  priority: string
  status: 'pending' | 'fulfilled' | 'expired'
  requested_at: string
  fulfilled_at?: string
  metadata?: any
}
```

---

## File Changes Summary

### New Files to Create

1. **Backend**:
   - `packages/api/services/ai_orchestrator_service.py` - AI routing service
   - `packages/api/schemas/decision_bundle_schema.py` - DecisionBundle schema
   - `packages/api/routers/decision_bundles.py` - Decision bundle endpoints

2. **Frontend**:
   - `packages/dashboard/src/components/soc/SystemRecommendation.tsx` - Recommendation display
   - `packages/dashboard/src/components/soc/GatedActions.tsx` - Action buttons with gates
   - `packages/dashboard/src/components/soc/DecisionLogViewer.tsx` - Log timeline viewer

### Files to Modify

1. **Backend**:
   - `packages/api/requirements.txt` - Add `openai>=1.0.0`
   - `packages/api/main.py` - Initialize orchestrator, include decision_bundles router
   - `packages/api/services/mongodb_service.py` - Add decision_log collection and methods
   - `packages/api/schemas/schemas.py` - Register DecisionBundle schema
   - `packages/api/schemas/validator.py` - Add DecisionBundle validation
   - `packages/api/services/triage_agent.py` - Use AI orchestrator for routing
   - `packages/api/routers/incidents.py` - Link incidents to decision bundles

2. **Frontend**:
   - `packages/dashboard/src/lib/api.ts` - Add decision bundle API functions
   - `packages/dashboard/src/types/soc.ts` - Add DecisionBundle types
   - `packages/dashboard/src/components/soc/IncidentDetailPanel.tsx` - Integrate new components
   - `packages/dashboard/src/components/soc/SOCDashboard.tsx` - Update if needed for new features

### Environment Variables to Add

```bash
# .env (packages/api/.env)
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
USE_MOCK_OPENROUTER=false
```

---

## Implementation Order

1. **Phase 1: Backend Foundation**
   - Create DecisionBundle schema
   - Add decision_log collection to MongoDB service
   - Create decision_bundles router with basic CRUD endpoints

2. **Phase 2: AI Orchestrator**
   - Create AI orchestrator service
   - Integrate OpenRouter for text tasks
   - Update triage agent to use orchestrator
   - Test routing logic

3. **Phase 3: Action Endpoints**
   - Implement dispatch endpoint
   - Implement freeze endpoint
   - Implement request-evidence endpoint
   - Add badge verification to all gated actions

4. **Phase 4: Frontend Components**
   - Create SystemRecommendation component
   - Create GatedActions component
   - Create DecisionLogViewer component
   - Update API client with new functions

5. **Phase 5: Integration**
   - Integrate components into IncidentDetailPanel
   - Connect to real API endpoints
   - Add error handling and loading states
   - Test end-to-end flow

6. **Phase 6: Polish**
   - Add UI animations and transitions
   - Improve error messages
   - Add tooltips and help text
   - Performance optimization

---

## Testing Strategy

1. **Schema Validation**: Test DecisionBundle schema with valid/invalid inputs
2. **MongoDB Operations**: Test decision_log CRUD operations in both mock and real modes
3. **AI Orchestrator**: Test routing logic, fallback mechanisms, cost tracking
4. **API Endpoints**: Test all endpoints with various inputs, badge verification, error cases
5. **UI Components**: Test components in isolation and integrated
6. **End-to-End**: Test full flow from incident creation → decision bundle → action execution

---

## Notes

- **ElevenLabs**: Not found in codebase. If needed for audio/text-to-speech, will need to be added separately.
- **Existing Gemini Integration**: Can be reused via orchestrator for multimodal tasks.
- **Badge System**: Already implemented, just needs to be integrated into action gates.
- **WebSocket**: Can be extended to push decision bundle updates in real-time.
- **Mock Mode**: All new services should support mock mode for development/testing.

