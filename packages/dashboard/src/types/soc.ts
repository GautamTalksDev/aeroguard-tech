// SOC Dashboard Shared Types

export interface Location {
  lat: number
  lng: number
  label: string
}

export interface Evidence {
  id: string
  imageUrl?: string
  sensorReadings?: Record<string, any>
  notes?: string
  timestamp?: string
  source?: string
  [key: string]: any
}

export interface Action {
  id: string
  label: string
  type: 'investigate' | 'ignore' | 'escalate' | 'freeze' | 'resolve' | 'flag' | string
}

export type IncidentStatus = 'new' | 'triaging' | 'dispatched' | 'resolved' | 'flagged'

export interface Incident {
  id: string
  title: string
  location: Location
  priorityScore: number // 0-100
  severity: 'low' | 'medium' | 'high' | 'critical'
  confidence: number // 0-1
  explanation: string
  status: IncidentStatus
  createdAt: string // ISO 8601 timestamp
  evidence: Evidence[]
  
  // Optional fields for backward compatibility
  incident_id?: string
  description?: string
  priority_score?: number
  conflict_score?: number
  signals?: any[]
  missing_evidence?: any[]
  hypotheses?: any[]
  key_signals?: any[]
  [key: string]: any
}

export interface WebSocketStatus {
  isConnected: boolean
  mode?: 'change_streams' | 'polling' | 'unknown'
  lastMessage?: any
  error?: string
}

// Decision Bundle Types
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

export interface ActionGate {
  enabled: boolean
  badge_required: boolean
  badge_type?: string
  [key: string]: any
}

export interface ActionGates {
  dispatch: ActionGate
  freeze: ActionGate
  request_evidence: ActionGate
  escalate: ActionGate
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

// New DecisionBundle structure with AI analysis
export interface IncidentAnalysis {
  incident_type: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  confidence: number
  explanation: string
  supporting_factors: string[]
}

export interface ModelVote {
  model: string
  vote: 'request_more_evidence' | 'dispatch_responder' | 'freeze_donation_flow' | 'monitor_only'
  confidence: number
  reasoning?: string
}

export interface Consensus {
  required: boolean
  modelsAgree: boolean
  votes: ModelVote[]
}

export interface Voice {
  call_priority: 'low' | 'medium' | 'high' | 'urgent'
  recipient_role: string
  message: string
  safety_note?: string
}

export interface DecisionBundleMeta {
  prompt_version: string
  models_used: string[]
  latency_ms: number
  createdAt: string
}

export interface DecisionBundle {
  bundle_id: string
  incident_id: string
  timestamp: string
  
  // New AI-generated fields
  incidentAnalysis: IncidentAnalysis
  recommendedAction: 'request_more_evidence' | 'dispatch_responder' | 'freeze_donation_flow' | 'monitor_only'
  consensus: Consensus
  voice: Voice
  meta: DecisionBundleMeta
  
  // Legacy fields (for backward compatibility)
  system_recommendation?: SystemRecommendation
  decision_log?: DecisionLogEntry[]
  action_gates?: ActionGates
  evidence_requests?: EvidenceRequest[]
  metadata?: any
}

