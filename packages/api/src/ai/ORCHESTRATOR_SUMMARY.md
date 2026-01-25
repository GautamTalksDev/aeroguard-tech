# AI Orchestrator - Implementation Summary

## Files Created

### 1. `packages/api/src/ai/orchestrator.py`
Main orchestrator module with:
- `AIOrchestrator` class
- `OrchestratorError` custom exception
- `generate_decision_bundle()` convenience function
- `demo_generate_decision_bundle()` demo function

### 2. Updated `packages/api/schemas/schemas.py`
Added `DECISION_BUNDLE_V2_SCHEMA` - TypeScript-compatible DecisionBundle schema

### 3. Updated `packages/api/schemas/validator.py`
Updated `validate_decision_bundle()` to try V2 schema first, fallback to V1

### 4. Updated `packages/api/src/ai/__init__.py`
Added exports for orchestrator

## Features Implemented

✅ **1. Multimodal Routing**
   - If input includes image/video: calls Gemini multimodal triage for `incidentAnalysis`
   - Otherwise: uses OpenRouter for text-only `incidentAnalysis`

✅ **2. OpenRouter Text Tasks** (Always called)
   - `fraud_pattern_analysis`: Text reasoning from signals
   - `explanation_synthesis`: Short analyst explanation
   - `incident_summary_for_voice`: Voice-safe dispatcher message

✅ **3. Recommended Action Decision**
   - Based on `incident_type` + `severity` + `confidence`
   - Rules:
     - `critical` + `confidence >= 0.8` + high-risk type → `freeze_donation_flow`
     - `high` + `confidence >= 0.7` → `dispatch_responder`
     - `medium` + `confidence >= 0.6` → `request_more_evidence`
     - Otherwise → `monitor_only`

✅ **4. Consensus for High-Risk Actions**
   - For `freeze_donation_flow`:
     - Requires 2 independent model votes
     - Vote 1: Gemini (if available) OR OpenRouter Model A (`claude-3.5-sonnet`)
     - Vote 2: OpenRouter Model B (`gpt-4-turbo`) - different provider/model
     - `modelsAgree` AND both `confidences >= 0.70` required
     - If consensus fails, overrides to `request_more_evidence`

✅ **5. Validated DecisionBundle Output**
   - Validates against `DecisionBundleV2` schema
   - Includes: `incidentAnalysis`, `recommendedAction`, `consensus`, `voice`, `meta`

## DecisionBundle Structure

```python
{
    "bundle_id": "bundle_...",
    "incident_id": "inc_...",
    "timestamp": "2024-01-24T10:35:00Z",
    "incidentAnalysis": {
        "incident_type": "suspicious_transaction",
        "severity": "high",
        "confidence": 0.85,
        "explanation": "...",
        "supporting_factors": ["...", "..."]
    },
    "recommendedAction": "dispatch_responder" | "freeze_donation_flow" | "request_more_evidence" | "monitor_only",
    "consensus": {
        "required": True/False,
        "modelsAgree": True/False,
        "votes": [
            {
                "model": "claude-3.5-sonnet",
                "vote": "freeze_donation_flow",
                "confidence": 0.85,
                "reasoning": "..."
            },
            ...
        ]
    },
    "voice": {
        "call_priority": "low" | "medium" | "high" | "urgent",
        "recipient_role": "security_analyst",
        "message": "...",
        "safety_note": "..."
    },
    "meta": {
        "prompt_version": "v1.0.0",
        "models_used": ["gemini-multimodal", "claude-3.5-sonnet", "gpt-4-turbo"],
        "latency_ms": 1250.0,
        "createdAt": "2024-01-24T10:35:00Z"
    }
}
```

## Usage

### Basic Usage

```python
from src.ai.orchestrator import generate_decision_bundle

bundle = await generate_decision_bundle(
    incident_id="inc_001",
    signals=[
        {"signal_id": "sig_001", "signal_type": "transaction", "value": 0.8, ...}
    ],
    image_base64="data:image/png;base64,...",  # Optional
    sensor={"temperature": 25.5},  # Optional
    location={"lat": 37.7749, "lng": -122.4194}  # Optional
)
```

### Using Orchestrator Directly

```python
from src.ai.orchestrator import AIOrchestrator

orchestrator = AIOrchestrator()
bundle = await orchestrator.generate_decision_bundle(
    incident_id="inc_001",
    signals=[...],
    image_base64="..."
)
```

### Running Demo

```python
from src.ai.orchestrator import demo_generate_decision_bundle
import asyncio

bundle = await demo_generate_decision_bundle()
```

Or from command line:

```bash
cd packages/api
python src/ai/orchestrator.py
```

## Consensus Logic

For `freeze_donation_flow`:

1. **Vote 1**: Gemini (if available) or OpenRouter Model A
2. **Vote 2**: OpenRouter Model B (different provider)
3. **Check**:
   - Both votes agree on `freeze_donation_flow`
   - Both confidences >= 0.70
4. **If consensus fails**: Override to `request_more_evidence`

## Error Handling

- `OrchestratorError`: Custom exception for orchestrator failures
- `SchemaValidationError`: If output doesn't match schema
- All errors include actionable messages and details

## Dependencies

- `src.ai.gemini_client`: For multimodal triage
- `src.ai.openrouter_client`: For text tasks and consensus
- `schemas.validator`: For schema validation
- `config`: For configuration

## Configuration

Uses models from config:
- `CONSENSUS_MODEL_A`: `anthropic/claude-3.5-sonnet` (default)
- `CONSENSUS_MODEL_B`: `openai/gpt-4-turbo` (default)
- `CONSENSUS_MIN_CONFIDENCE`: 0.70

## Mock Mode

If Gemini or OpenRouter are in mock mode, the orchestrator will:
- Use mock responses for incident analysis
- Use mock responses for text tasks
- Still generate valid DecisionBundle structure
- Consensus will use available models or fallback to mock votes

