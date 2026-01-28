# Gemini Triage Agent

## Overview

Advanced triage agent using Gemini AI with function calling, strict JSON schema validation, and automatic retry on validation failures.

## Features

### ✅ Function Calling
The agent can call 4 functions during analysis:

1. **link_incidents()** - Link related incidents
   - Parameters: `incident_ids[]`, `link_type`, `confidence`, `reasoning`
   - Called when: Signals suggest related incidents

2. **request_more_evidence()** - Request additional evidence
   - Parameters: `evidence_types[]`, `priority`, `reason`
   - Called when: Confidence is low

3. **freeze_flow()** - Pause signal processing
   - Parameters: `duration_seconds`, `reason`, `affected_signals[]`
   - Called when: Signals are highly conflicting

4. **escalate_to_human()** - Escalate to human analyst
   - Parameters: `severity`, `reason`, `recommended_actions[]`, `context_summary`
   - Called when: Confidence is critically low

### ✅ Strict JSON Schema Validation
- Validates all outputs against `TriageResponse` schema
- Ensures all required fields present
- Validates number ranges (0-1 for confidence/conflict_score)
- Validates array minimums (hypotheses min 1)

### ✅ Auto-Retry with Repair
- Up to 2 retries if validation fails
- Repair prompt includes specific validation errors
- Falls back to mock if all retries fail

### ✅ Mock Mode
- Deterministic JSON responses (same input = same output)
- Simulated function call traces
- Function calls included in `analysis_metadata.function_calls[]`

## API Endpoint

**POST** `/api/v1/triage/triage/request`

**Request:** `TriageRequest` schema

**Response:** `TriageResponse` schema with function calls in metadata

## Example Response

```json
{
  "request_id": "triage_001",
  "confidence": 0.72,
  "conflict_score": 0.45,
  "missing_evidence": [
    {
      "evidence_type": "historical",
      "description": "Historical patterns",
      "impact": "high",
      "suggested_sources": ["historical_db"]
    }
  ],
  "hypotheses": [
    {
      "hypothesis_id": "hyp_0",
      "description": "Market volatility hypothesis",
      "probability": 0.65,
      "confidence": 0.75,
      "supporting_signals": ["sig_001"],
      "contradicting_signals": [],
      "reasoning": "Analysis based on signals"
    }
  ],
  "counterfactuals": [
    {
      "counterfactual_id": "cf_1",
      "description": "If signal values were inverted",
      "scenario": "signal_change",
      "impact": {
        "confidence_change": 0.15,
        "hypothesis_change": []
      },
      "conditions": ["Signal value inversion"]
    }
  ],
  "timestamp": "2024-01-24T10:00:00Z",
  "analysis_metadata": {
    "model_version": "v1.0.0",
    "processing_time_ms": 245,
    "signals_analyzed": 3,
    "warnings": [],
    "function_calls": [
      {
        "function_name": "request_more_evidence",
        "parameters": {
          "evidence_types": ["historical", "external"],
          "priority": "high",
          "reason": "Confidence below threshold"
        },
        "call_id": "call_0",
        "timestamp": "2024-01-24T10:00:00Z"
      }
    ]
  }
}
```

## Validation Retry Flow

1. **Initial Request** → Gemini generates response
2. **Validation** → Check against schema
3. **If Invalid:**
   - Build repair prompt with specific errors
   - Retry (attempt 1)
   - If still invalid, retry again (attempt 2)
   - If still invalid, use mock response

## Mock Mode Behavior

### Deterministic Responses
- Same `TriageRequest` always produces same response
- Uses MD5 hash of request for determinism
- Confidence/conflict scores based on hash

### Simulated Function Calls
Function calls are generated based on:
- **request_more_evidence**: Called if hash % 3 == 0
- **freeze_flow**: Called if conflict_score > 0.4
- **escalate_to_human**: Called if confidence < 0.4

All function calls included in `analysis_metadata.function_calls[]`

## Enabling Real Gemini

1. Set environment variable:
   ```env
   USE_MOCK_GEMINI=false
   GEMINI_API_KEY=your_key_here
   ```

2. The agent will:
   - Use real Gemini API
   - Call functions during analysis
   - Extract function calls from response
   - Include in metadata

## Testing

### Test with Mock
```bash
curl -X POST http://localhost:8000/api/v1/triage/triage/request \
  -H "Content-Type: application/json" \
  -d @triage_request.json
```

### Test Validation Retry
Send invalid response from Gemini (simulated) - agent will retry automatically.

### Test Function Calls
Check `analysis_metadata.function_calls[]` in response for called functions.

## Error Handling

- **Invalid Input**: HTTP 422 with validation errors
- **Validation Failure**: Auto-retry up to 2 times
- **All Retries Failed**: Falls back to mock response
- **Gemini Error**: Falls back to mock response

