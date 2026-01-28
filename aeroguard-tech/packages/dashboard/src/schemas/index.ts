/**
 * Schema exports
 * Centralized export point for all AI output validation schemas
 */

// Incident schemas
export {
  IncidentAnalysisSchema,
  IncidentSchema,
  type IncidentAnalysis,
  type Incident,
  validateIncident,
  validateIncidentAnalysis,
  safeValidateIncident,
  exampleIncidentAnalysis,
  exampleIncident
} from './incident'

// Decision Bundle schemas
export {
  RecommendedActionSchema,
  ModelVoteSchema,
  ConsensusSchema,
  VoiceSchema,
  DecisionBundleMetaSchema,
  IncidentAnalysisSchema as DecisionBundleIncidentAnalysisSchema,
  DecisionBundleSchema,
  type RecommendedAction,
  type ModelVote,
  type Consensus,
  type Voice,
  type DecisionBundleMeta,
  type DecisionBundle,
  validateDecisionBundle,
  safeValidateDecisionBundle,
  validateRecommendedAction,
  validateConsensus,
  validateVoice,
  validateDecisionBundleMeta,
  exampleDecisionBundle,
  exampleDecisionBundleWithDisagreement
} from './decisionBundle'

/**
 * Utility function to validate any AI output
 */
import { z } from 'zod'
import { IncidentSchema } from './incident'
import { DecisionBundleSchema } from './decisionBundle'

export function validateAIOutput(data: unknown, type: 'incident' | 'decisionBundle'): {
  success: boolean
  data?: any
  error?: z.ZodError
} {
  const schema = type === 'incident' ? IncidentSchema : DecisionBundleSchema
  const result = schema.safeParse(data)
  
  if (result.success) {
    return { success: true, data: result.data }
  }
  
  return { success: false, error: result.error }
}

/**
 * Format validation errors for display
 */
export function formatValidationErrors(error: z.ZodError): string[] {
  return error.errors.map(err => {
    const path = err.path.join('.')
    return path 
      ? `${path}: ${err.message}`
      : err.message
  })
}

