# AI Output Validation Schemas

This directory contains strict TypeScript types and Zod schemas for validating AI-generated outputs.

## Schemas

### Incident Schema (`incident.ts`)
Validates incident analysis outputs from AI models.

**Key Fields:**
- `incidentAnalysis`: Analysis of the incident including type, severity, confidence, explanation, and supporting factors

### Decision Bundle Schema (`decisionBundle.ts`)
Validates complete decision bundles from AI analysis.

**Required Fields:**
- `incidentAnalysis`: Analysis of the incident
- `recommendedAction`: One of `request_more_evidence`, `dispatch_responder`, `freeze_donation_flow`, `monitor_only`
- `consensus`: Consensus information from multiple models including votes
- `voice`: Voice/call information for notifications
- `meta`: Metadata about the decision bundle generation

## Usage

### Basic Validation

```typescript
import { validateDecisionBundle, safeValidateDecisionBundle } from '@/schemas'

// Throws on validation error
try {
  const bundle = validateDecisionBundle(aiOutput)
  console.log('Valid bundle:', bundle)
} catch (error) {
  console.error('Validation failed:', error)
}

// Returns result object (doesn't throw)
const result = safeValidateDecisionBundle(aiOutput)
if (result.success) {
  console.log('Valid bundle:', result.data)
} else {
  console.error('Validation errors:', result.error.errors)
}
```

### Component Integration

```typescript
import { DecisionBundleSchema, type DecisionBundle } from '@/schemas'
import { useQuery } from '@tanstack/react-query'

function useDecisionBundle(bundleId: string) {
  return useQuery({
    queryKey: ['decisionBundle', bundleId],
    queryFn: async () => {
      const response = await fetch(`/api/v1/decision-bundles/${bundleId}`)
      const data = await response.json()
      
      // Validate the response
      return DecisionBundleSchema.parse(data.bundle)
    }
  })
}
```

### Error Handling

```typescript
import { safeValidateDecisionBundle, formatValidationErrors } from '@/schemas'

function handleAIOutput(data: unknown) {
  const result = safeValidateDecisionBundle(data)
  
  if (!result.success) {
    const errors = formatValidationErrors(result.error)
    console.error('Validation errors:')
    errors.forEach(err => console.error(`  - ${err}`))
    return null
  }
  
  return result.data
}
```

## Examples

See the `exampleDecisionBundle` and `exampleIncident` exports in each schema file for complete examples.

## Type Safety

All schemas export TypeScript types that can be used throughout your application:

```typescript
import type { DecisionBundle, RecommendedAction, Consensus } from '@/schemas'

function processBundle(bundle: DecisionBundle) {
  const action: RecommendedAction = bundle.recommendedAction
  const consensus: Consensus = bundle.consensus
  
  if (consensus.modelsAgree) {
    console.log('All models agree on:', action)
  } else {
    console.log('Models disagree, votes:', consensus.votes)
  }
}
```

