import { z } from 'zod'

/**
 * Incident Analysis Schema
 * Validates AI-generated incident analysis outputs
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
 * Incident Schema (full)
 * Validates complete incident data from AI outputs
 */
export const IncidentSchema = z.object({
  incident_id: z.string().min(1, 'Incident ID is required'),
  title: z.string().min(1, 'Title is required'),
  description: z.string().optional(),
  location: z.object({
    lat: z.number(),
    lng: z.number(),
    label: z.string().optional()
  }).optional(),
  priority_score: z.number().min(0).max(100).optional(),
  conflict_score: z.number().min(0).max(1).optional(),
  confidence: z.number().min(0).max(1).optional(),
  severity: z.enum(['low', 'medium', 'high', 'critical']).optional(),
  status: z.enum(['new', 'triaging', 'dispatched', 'resolved', 'flagged']).optional(),
  created_at: z.string().datetime().optional(),
  updated_at: z.string().datetime().optional(),
  signals: z.array(z.any()).optional(),
  missing_evidence: z.array(z.any()).optional(),
  hypotheses: z.array(z.any()).optional(),
  key_signals: z.array(z.any()).optional(),
  // AI-generated analysis
  incident_analysis: IncidentAnalysisSchema.optional()
})

export type Incident = z.infer<typeof IncidentSchema>

/**
 * Validate incident data
 */
export function validateIncident(data: unknown): Incident {
  return IncidentSchema.parse(data)
}

/**
 * Validate incident analysis
 */
export function validateIncidentAnalysis(data: unknown): IncidentAnalysis {
  return IncidentAnalysisSchema.parse(data)
}

/**
 * Safe validation (returns result instead of throwing)
 */
export function safeValidateIncident(data: unknown): { success: true; data: Incident } | { success: false; error: z.ZodError } {
  const result = IncidentSchema.safeParse(data)
  if (result.success) {
    return { success: true, data: result.data }
  }
  return { success: false, error: result.error }
}

/**
 * Example incident analysis
 */
export const exampleIncidentAnalysis: IncidentAnalysis = {
  incident_type: 'suspicious_transaction',
  severity: 'high',
  confidence: 0.85,
  explanation: 'Multiple signals indicate a potential fraudulent transaction pattern. The transaction amount is unusually high for this account, and it occurs at an atypical time. Network analysis shows connections to previously flagged addresses.',
  supporting_factors: [
    'Transaction amount 10x higher than account average',
    'Occurs at 3:00 AM local time (unusual for this account)',
    'Destination address linked to 3 previous fraud reports',
    'Account login from new device and location'
  ]
}

/**
 * Example incident with analysis
 */
export const exampleIncident: Incident = {
  incident_id: 'inc_20240124_001',
  title: 'Suspicious High-Value Transaction',
  description: 'Unusual transaction pattern detected',
  priority_score: 85,
  conflict_score: 0.2,
  confidence: 0.85,
  severity: 'high',
  status: 'new',
  created_at: '2024-01-24T10:30:00Z',
  incident_analysis: exampleIncidentAnalysis
}

