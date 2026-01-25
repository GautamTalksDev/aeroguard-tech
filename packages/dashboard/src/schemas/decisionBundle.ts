import { z } from 'zod'

/**
 * Recommended Action Schema
 * Validates the recommended action from AI analysis
 */
export const RecommendedActionSchema = z.enum([
  'request_more_evidence',
  'dispatch_responder',
  'freeze_donation_flow',
  'monitor_only'
], {
  errorMap: () => ({ 
    message: 'Recommended action must be one of: request_more_evidence, dispatch_responder, freeze_donation_flow, monitor_only' 
  })
})

export type RecommendedAction = z.infer<typeof RecommendedActionSchema>

/**
 * Model Vote Schema
 * Represents a vote from a specific AI model
 */
export const ModelVoteSchema = z.object({
  model: z.string().min(1, 'Model name is required'),
  vote: RecommendedActionSchema,
  confidence: z.number().min(0).max(1, 'Confidence must be between 0 and 1'),
  reasoning: z.string().optional()
})

export type ModelVote = z.infer<typeof ModelVoteSchema>

/**
 * Consensus Schema
 * Validates consensus information from multiple AI models
 */
export const ConsensusSchema = z.object({
  required: z.boolean(),
  modelsAgree: z.boolean(),
  votes: z.array(ModelVoteSchema).min(1, 'At least one vote is required')
})

export type Consensus = z.infer<typeof ConsensusSchema>

/**
 * Voice Schema
 * Validates voice/call information for notifications
 */
export const VoiceSchema = z.object({
  call_priority: z.enum(['low', 'medium', 'high', 'urgent'], {
    errorMap: () => ({ message: 'Call priority must be one of: low, medium, high, urgent' })
  }),
  recipient_role: z.string().min(1, 'Recipient role is required'),
  message: z.string().min(1, 'Message is required'),
  safety_note: z.string().optional()
})

export type Voice = z.infer<typeof VoiceSchema>

/**
 * Decision Bundle Meta Schema
 * Validates metadata about the decision bundle generation
 */
export const DecisionBundleMetaSchema = z.object({
  prompt_version: z.string().min(1, 'Prompt version is required'),
  models_used: z.array(z.string()).min(1, 'At least one model must be specified'),
  latency_ms: z.number().min(0, 'Latency must be non-negative'),
  createdAt: z.string().datetime('CreatedAt must be a valid ISO 8601 datetime')
})

export type DecisionBundleMeta = z.infer<typeof DecisionBundleMetaSchema>

/**
 * Incident Analysis Schema (for DecisionBundle)
 * Same as in incident.ts but included here for completeness
 */
export const IncidentAnalysisSchema = z.object({
  incident_type: z.string().min(1, 'Incident type is required'),
  severity: z.enum(['low', 'medium', 'high', 'critical'], {
    errorMap: () => ({ message: 'Severity must be one of: low, medium, high, critical' })
  }),
  confidence: z.number().min(0).max(1, 'Confidence must be between 0 and 1'),
  explanation: z.string().min(10, 'Explanation must be at least 10 characters'),
  supporting_factors: z.array(z.string()).min(1, 'At least one supporting factor is required')
})

export type IncidentAnalysis = z.infer<typeof IncidentAnalysisSchema>

/**
 * Decision Bundle Schema
 * Complete schema for AI-generated decision bundles
 */
export const DecisionBundleSchema = z.object({
  bundle_id: z.string().regex(/^bundle_[a-zA-Z0-9_-]+$/, 'Bundle ID must match pattern: bundle_*'),
  incident_id: z.string().min(1, 'Incident ID is required'),
  timestamp: z.string().datetime('Timestamp must be a valid ISO 8601 datetime'),
  
  // AI-generated analysis
  incidentAnalysis: IncidentAnalysisSchema,
  
  // Recommended action
  recommendedAction: RecommendedActionSchema,
  
  // Consensus from multiple models
  consensus: ConsensusSchema,
  
  // Voice/call information
  voice: VoiceSchema,
  
  // Metadata
  meta: DecisionBundleMetaSchema,
  
  // Optional fields (for compatibility with existing DecisionBundle type)
  system_recommendation: z.object({
    action: z.string(),
    confidence: z.number().min(0).max(1),
    reasoning: z.string(),
    priority: z.enum(['low', 'medium', 'high', 'critical'])
  }).optional(),
  decision_log: z.array(z.any()).optional(),
  action_gates: z.any().optional(),
  evidence_requests: z.array(z.any()).optional()
})

export type DecisionBundle = z.infer<typeof DecisionBundleSchema>

/**
 * Validate decision bundle
 */
export function validateDecisionBundle(data: unknown): DecisionBundle {
  return DecisionBundleSchema.parse(data)
}

/**
 * Safe validation (returns result instead of throwing)
 */
export function safeValidateDecisionBundle(data: unknown): { success: true; data: DecisionBundle } | { success: false; error: z.ZodError } {
  const result = DecisionBundleSchema.safeParse(data)
  if (result.success) {
    return { success: true, data: result.data }
  }
  return { success: false, error: result.error }
}

/**
 * Validate individual components
 */
export function validateRecommendedAction(data: unknown): RecommendedAction {
  return RecommendedActionSchema.parse(data)
}

export function validateConsensus(data: unknown): Consensus {
  return ConsensusSchema.parse(data)
}

export function validateVoice(data: unknown): Voice {
  return VoiceSchema.parse(data)
}

export function validateDecisionBundleMeta(data: unknown): DecisionBundleMeta {
  return DecisionBundleMetaSchema.parse(data)
}

/**
 * Example Decision Bundle
 */
export const exampleDecisionBundle: DecisionBundle = {
  bundle_id: 'bundle_inc_20240124_001',
  incident_id: 'inc_20240124_001',
  timestamp: '2024-01-24T10:35:00Z',
  
  incidentAnalysis: {
    incident_type: 'suspicious_transaction',
    severity: 'high',
    confidence: 0.85,
    explanation: 'Multiple signals indicate a potential fraudulent transaction pattern. The transaction amount is unusually high for this account, and it occurs at an atypical time.',
    supporting_factors: [
      'Transaction amount 10x higher than account average',
      'Occurs at 3:00 AM local time (unusual for this account)',
      'Destination address linked to 3 previous fraud reports',
      'Account login from new device and location'
    ]
  },
  
  recommendedAction: 'dispatch_responder',
  
  consensus: {
    required: true,
    modelsAgree: true,
    votes: [
      {
        model: 'gemini-pro',
        vote: 'dispatch_responder',
        confidence: 0.88,
        reasoning: 'High confidence based on multiple converging signals'
      },
      {
        model: 'claude-3.5-sonnet',
        vote: 'dispatch_responder',
        confidence: 0.85,
        reasoning: 'Pattern matches known fraud indicators'
      },
      {
        model: 'gpt-4',
        vote: 'dispatch_responder',
        confidence: 0.82,
        reasoning: 'Severity and confidence levels warrant immediate response'
      }
    ]
  },
  
  voice: {
    call_priority: 'high',
    recipient_role: 'security_analyst',
    message: 'High-priority incident detected: Suspicious transaction pattern requires immediate review. Transaction amount is 10x account average and occurs at unusual time.',
    safety_note: 'Verify recipient identity before sharing sensitive details'
  },
  
  meta: {
    prompt_version: 'v2.1.0',
    models_used: ['gemini-pro', 'claude-3.5-sonnet', 'gpt-4'],
    latency_ms: 1250,
    createdAt: '2024-01-24T10:35:00Z'
  }
}

/**
 * Example with disagreement (models don't agree)
 */
export const exampleDecisionBundleWithDisagreement: DecisionBundle = {
  bundle_id: 'bundle_inc_20240124_002',
  incident_id: 'inc_20240124_002',
  timestamp: '2024-01-24T10:40:00Z',
  
  incidentAnalysis: {
    incident_type: 'unusual_activity',
    severity: 'medium',
    confidence: 0.65,
    explanation: 'Some signals suggest unusual activity, but the pattern is not clearly malicious. Additional context needed.',
    supporting_factors: [
      'Activity occurs outside normal hours',
      'New device detected',
      'No previous fraud history for this account'
    ]
  },
  
  recommendedAction: 'request_more_evidence',
  
  consensus: {
    required: true,
    modelsAgree: false,
    votes: [
      {
        model: 'gemini-pro',
        vote: 'request_more_evidence',
        confidence: 0.70,
        reasoning: 'Insufficient evidence for immediate action'
      },
      {
        model: 'claude-3.5-sonnet',
        vote: 'monitor_only',
        confidence: 0.65,
        reasoning: 'Low risk, monitor for escalation'
      },
      {
        model: 'gpt-4',
        vote: 'request_more_evidence',
        confidence: 0.68,
        reasoning: 'Need more context before deciding'
      }
    ]
  },
  
  voice: {
    call_priority: 'medium',
    recipient_role: 'analyst',
    message: 'Medium-priority incident: Unusual activity detected but requires additional evidence before action.',
    safety_note: 'Standard verification procedures apply'
  },
  
  meta: {
    prompt_version: 'v2.1.0',
    models_used: ['gemini-pro', 'claude-3.5-sonnet', 'gpt-4'],
    latency_ms: 980,
    createdAt: '2024-01-24T10:40:00Z'
  }
}

