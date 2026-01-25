/**
 * Usage Examples for AI Output Validation Schemas
 * 
 * This file demonstrates how to use the validation schemas
 * in various scenarios.
 */

import {
  validateDecisionBundle,
  safeValidateDecisionBundle,
  validateIncident,
  safeValidateIncident,
  formatValidationErrors,
  exampleDecisionBundle,
  exampleIncident,
  type DecisionBundle,
  type Incident
} from './index'

/**
 * Example 1: Basic validation with error handling
 */
export function example1_BasicValidation() {
  const aiOutput = {
    bundle_id: 'bundle_123',
    incident_id: 'inc_123',
    timestamp: '2024-01-24T10:35:00Z',
    incidentAnalysis: {
      incident_type: 'fraud',
      severity: 'high',
      confidence: 0.9,
      explanation: 'Multiple indicators suggest fraudulent activity',
      supporting_factors: ['Factor 1', 'Factor 2']
    },
    recommendedAction: 'dispatch_responder',
    consensus: {
      required: true,
      modelsAgree: true,
      votes: [
        {
          model: 'gemini-pro',
          vote: 'dispatch_responder',
          confidence: 0.9
        }
      ]
    },
    voice: {
      call_priority: 'high',
      recipient_role: 'analyst',
      message: 'High priority incident detected'
    },
    meta: {
      prompt_version: 'v1.0',
      models_used: ['gemini-pro'],
      latency_ms: 1000,
      createdAt: '2024-01-24T10:35:00Z'
    }
  }

  // Safe validation (doesn't throw)
  const result = safeValidateDecisionBundle(aiOutput)
  
  if (result.success) {
    console.log('✅ Valid decision bundle:', result.data)
    return result.data
  } else {
    console.error('❌ Validation failed:')
    const errors = formatValidationErrors(result.error)
    errors.forEach(err => console.error(`  - ${err}`))
    return null
  }
}

/**
 * Example 2: Validation with try-catch
 */
export function example2_ValidationWithTryCatch() {
  try {
    const bundle = validateDecisionBundle(exampleDecisionBundle)
    console.log('✅ Valid bundle:', bundle)
    return bundle
  } catch (error) {
    console.error('❌ Validation error:', error)
    throw error
  }
}

/**
 * Example 3: Validating API responses
 */
export async function example3_ValidateAPIResponse() {
  try {
    const response = await fetch('/api/v1/decision-bundles/bundle_123')
    const data = await response.json()
    
    // Validate the response
    const bundle = validateDecisionBundle(data.bundle)
    
    console.log('✅ API response validated:', bundle)
    return bundle
  } catch (error) {
    console.error('❌ API response validation failed:', error)
    throw error
  }
}

/**
 * Example 4: Type-safe processing
 */
export function example4_TypeSafeProcessing(bundle: DecisionBundle) {
  // TypeScript knows the exact structure
  const action = bundle.recommendedAction
  const consensus = bundle.consensus
  
  console.log('Recommended action:', action)
  console.log('Models agree:', consensus.modelsAgree)
  console.log('Votes:', consensus.votes.length)
  
  // Type-safe access to nested properties
  if (bundle.incidentAnalysis.severity === 'critical') {
    console.log('⚠️ Critical incident detected!')
  }
  
  // Type-safe enum checking
  if (bundle.voice.call_priority === 'urgent') {
    console.log('🚨 Urgent call required')
  }
}

/**
 * Example 5: Partial validation
 */
export function example5_PartialValidation(data: unknown) {
  // Validate just the consensus
  const { ConsensusSchema } = require('./decisionBundle')
  
  try {
    const consensus = ConsensusSchema.parse(data)
    console.log('✅ Consensus validated:', consensus)
    return consensus
  } catch (error) {
    console.error('❌ Consensus validation failed:', error)
    return null
  }
}

/**
 * Example 6: Validating incident data
 */
export function example6_ValidateIncident() {
  const incidentData = {
    incident_id: 'inc_123',
    title: 'Suspicious Activity',
    incident_analysis: {
      incident_type: 'fraud',
      severity: 'high',
      confidence: 0.85,
      explanation: 'Multiple signals indicate potential fraud',
      supporting_factors: ['Signal 1', 'Signal 2']
    }
  }
  
  const result = safeValidateIncident(incidentData)
  
  if (result.success) {
    console.log('✅ Valid incident:', result.data)
    return result.data
  } else {
    console.error('❌ Validation failed:')
    formatValidationErrors(result.error).forEach(err => console.error(`  - ${err}`))
    return null
  }
}

/**
 * Example 7: React hook with validation
 */
export function example7_ReactHook() {
  // This would be used in a React component
  /*
  import { useQuery } from '@tanstack/react-query'
  import { safeValidateDecisionBundle } from '@/schemas'
  
  function useDecisionBundle(bundleId: string) {
    return useQuery({
      queryKey: ['decisionBundle', bundleId],
      queryFn: async () => {
        const response = await fetch(`/api/v1/decision-bundles/${bundleId}`)
        const data = await response.json()
        
        const result = safeValidateDecisionBundle(data.bundle)
        if (!result.success) {
          throw new Error(`Validation failed: ${formatValidationErrors(result.error).join(', ')}`)
        }
        
        return result.data
      }
    })
  }
  */
}

/**
 * Example 8: Validating with custom error messages
 */
export function example8_CustomErrorHandling(data: unknown) {
  const result = safeValidateDecisionBundle(data)
  
  if (!result.success) {
    // Group errors by field
    const errorsByField: Record<string, string[]> = {}
    
    result.error.errors.forEach(err => {
      const field = err.path.join('.') || 'root'
      if (!errorsByField[field]) {
        errorsByField[field] = []
      }
      errorsByField[field].push(err.message)
    })
    
    // Display user-friendly error messages
    console.error('Validation errors by field:')
    Object.entries(errorsByField).forEach(([field, messages]) => {
      console.error(`  ${field}:`)
      messages.forEach(msg => console.error(`    - ${msg}`))
    })
    
    return null
  }
  
  return result.data
}

// Export examples for testing
export const examples = {
  example1_BasicValidation,
  example2_ValidationWithTryCatch,
  example3_ValidateAPIResponse,
  example4_TypeSafeProcessing,
  example5_PartialValidation,
  example6_ValidateIncident,
  example8_CustomErrorHandling
}

