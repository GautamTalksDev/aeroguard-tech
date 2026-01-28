# AeroGuard JSON Schemas

## Overview

All API endpoints use strict JSON schema validation. Non-conforming outputs are automatically rejected with detailed error messages.

## Schemas

### 1. SignalIngest
Time-series event signal for ingestion.

**Required Fields:**
- `signal_id` (string): Unique identifier
- `signal_type` (enum): market, technical, sentiment, regulatory, operational, security, financial, custom
- `timestamp` (ISO 8601): Event timestamp
- `value` (number -1 to 1): Normalized signal value
- `source` (string): Source system

**Example:**
```json
{
  "signal_id": "sig_market_20240124_001",
  "signal_type": "market",
  "timestamp": "2024-01-24T10:30:00Z",
  "value": 0.75,
  "source": "market_data_feed_v2",
  "metadata": {
    "confidence": 0.9,
    "tags": ["high-priority"]
  }
}
```

### 2. TriageRequest
Bundle of competing signals for triage analysis.

**Required Fields:**
- `request_id` (string): Unique request identifier
- `signals` (array): Array of signal objects (min 1, max 100)
- `context` (object): Analysis context with timeframe and domain

**Example:**
```json
{
  "request_id": "triage_20240124_001",
  "signals": [
    {
      "signal_id": "sig_market_001",
      "signal_type": "market",
      "timestamp": "2024-01-24T10:30:00Z",
      "value": 0.8
    }
  ],
  "context": {
    "timeframe": "intraday",
    "domain": "trading",
    "priority": "high"
  }
}
```

### 3. TriageResponse
Triage analysis response - **MUST include all required fields**.

**Required Fields:**
- `request_id` (string)
- `confidence` (number 0-1): Overall confidence
- `conflict_score` (number 0-1): Level of signal conflict
- `missing_evidence` (array): List of missing evidence objects
- `hypotheses` (array): Ranked hypotheses (min 1)
- `counterfactuals` (array): Counterfactual scenarios
- `timestamp` (ISO 8601)
- `analysis_metadata` (object): Processing metadata

**Example:**
```json
{
  "request_id": "triage_20240124_001",
  "confidence": 0.72,
  "conflict_score": 0.45,
  "missing_evidence": [
    {
      "evidence_type": "historical",
      "description": "Historical price patterns",
      "impact": "high",
      "suggested_sources": ["historical_db"]
    }
  ],
  "hypotheses": [
    {
      "hypothesis_id": "hyp_market_volatility",
      "description": "Market experiencing volatility",
      "probability": 0.65,
      "confidence": 0.75,
      "supporting_signals": ["sig_market_001"],
      "contradicting_signals": [],
      "reasoning": "Strong market signals"
    }
  ],
  "counterfactuals": [
    {
      "counterfactual_id": "cf_technical_reversal",
      "description": "If technical signal showed positive",
      "scenario": "signal_change",
      "impact": {
        "confidence_change": 0.15,
        "hypothesis_change": []
      },
      "conditions": []
    }
  ],
  "timestamp": "2024-01-24T10:31:00Z",
  "analysis_metadata": {
    "model_version": "v2.1.0",
    "processing_time_ms": 245,
    "signals_analyzed": 3,
    "warnings": []
  }
}
```

### 4. GeminiFunctionCalls
Function call requests from Gemini AI.

**Supported Functions:**
- `request_more_evidence`: Request additional evidence
- `freeze_flow`: Pause signal processing
- `link_incidents`: Link related incidents
- `escalate_to_human`: Escalate to human analyst

**Example:**
```json
{
  "function_name": "request_more_evidence",
  "parameters": {
    "evidence_types": ["historical", "external"],
    "priority": "high",
    "reason": "Conflicting signals require additional context"
  },
  "call_id": "call_20240124_001",
  "timestamp": "2024-01-24T10:31:00Z"
}
```

### 5. AuditRecord
Audit record - **MUST include Solana transaction + badge requirement**.

**Required Fields:**
- `audit_id` (string)
- `timestamp` (ISO 8601)
- `action_type` (enum)
- `actor` (object): Actor information
- `solana_transaction` (object): **REQUIRED** - Transaction details
- `badge_requirement` (object): **REQUIRED** - Badge verification
- `metadata` (object): Additional metadata

**Example:**
```json
{
  "audit_id": "audit_20240124_001",
  "timestamp": "2024-01-24T10:31:00Z",
  "action_type": "triage_response",
  "actor": {
    "actor_id": "analyst_001",
    "actor_type": "user",
    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"
  },
  "solana_transaction": {
    "tx_signature": "5VERv8NMvzbJMEkV8xnrLkEaWRt6p5SXZUTrjvT4T6wu7fGfNdkPKkapz8v6Nqdksnmbi11WiKSmg8qpB4bzfN2",
    "status": "confirmed",
    "block_time": 1706094660,
    "slot": 250000000,
    "fee": 5000
  },
  "badge_requirement": {
    "required": true,
    "badge_type": "analyst",
    "criteria": {
      "min_confidence": 0.7,
      "min_experience_level": "mid"
    },
    "badge_id": "badge_analyst_20240124_001",
    "badge_verified": true
  },
  "metadata": {
    "request_id": "triage_20240124_001",
    "ip_address": "192.168.1.100"
  }
}
```

## Validation

All schemas are validated using JSON Schema Draft 7. Validation errors return HTTP 422 with detailed error messages.

**Validation Features:**
- Strict mode: Rejects additional properties not in schema
- Type checking: Enforces data types
- Range validation: Enforces min/max values
- Enum validation: Enforces allowed values
- Required fields: All required fields must be present

## API Endpoints

- `POST /api/v1/triage/signal/ingest` - Ingest signal (validates SignalIngest)
- `POST /api/v1/triage/triage/request` - Triage request (validates TriageRequest and TriageResponse)
- `POST /api/v1/triage/function-call` - Handle function call (validates GeminiFunctionCalls)
- `GET /api/v1/triage/schemas/{schema_name}` - Get schema definition
- `GET /api/v1/triage/schemas/{schema_name}/example` - Get schema example

## Error Response Format

```json
{
  "error": "Schema validation failed",
  "message": "Schema validation failed for TriageResponse: ...",
  "errors": [
    "Field 'confidence': 1.5 is greater than the maximum of 1.0",
    "Field 'missing_evidence': [] is too short"
  ]
}
```

