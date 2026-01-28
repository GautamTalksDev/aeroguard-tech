# AI Output Validation Schemas - Summary

## Files Created

1. **`incident.ts`** - Incident analysis validation
2. **`decisionBundle.ts`** - Decision bundle validation (with all required fields)
3. **`index.ts`** - Centralized exports
4. **`examples.ts`** - Usage examples
5. **`README.md`** - Documentation

## Decision Bundle Schema Structure

The `DecisionBundleSchema` includes all required fields as specified:

### Required Fields

1. **`incidentAnalysis`** (object)
   - `incident_type`: string
   - `severity`: 'low' | 'medium' | 'high' | 'critical'
   - `confidence`: number (0-1)
   - `explanation`: string (min 10 chars)
   - `supporting_factors`: string[] (min 1 item)

2. **`recommendedAction`** (enum)
   - One of: `"request_more_evidence"`, `"dispatch_responder"`, `"freeze_donation_flow"`, `"monitor_only"`

3. **`consensus`** (object)
   - `required`: boolean
   - `modelsAgree`: boolean
   - `votes`: array of ModelVote objects
     - Each vote has: `model` (string), `vote` (RecommendedAction), `confidence` (0-1), `reasoning` (optional)

4. **`voice`** (object)
   - `call_priority`: 'low' | 'medium' | 'high' | 'urgent'
   - `recipient_role`: string
   - `message`: string
   - `safety_note`: string (optional)

5. **`meta`** (object)
   - `prompt_version`: string
   - `models_used`: string[] (min 1)
   - `latency_ms`: number (>= 0)
   - `createdAt`: ISO 8601 datetime string

## Quick Start

```typescript
import { validateDecisionBundle, exampleDecisionBundle } from '@/schemas'

// Validate example
const bundle = validateDecisionBundle(exampleDecisionBundle)
console.log('Valid bundle:', bundle)
```

## Validation Functions

- `validateDecisionBundle(data)` - Throws on error
- `safeValidateDecisionBundle(data)` - Returns result object
- `validateIncident(data)` - Throws on error
- `safeValidateIncident(data)` - Returns result object
- `formatValidationErrors(error)` - Format errors for display

## Type Exports

All schemas export TypeScript types:
- `DecisionBundle`
- `Incident`
- `IncidentAnalysis`
- `RecommendedAction`
- `Consensus`
- `Voice`
- `DecisionBundleMeta`
- `ModelVote`

