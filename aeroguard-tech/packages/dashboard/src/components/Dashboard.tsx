import { useState, useEffect, useCallback } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import axios, { AxiosError } from 'axios'
import UncertaintyVisualization from './visualizations/UncertaintyVisualization'
import CompetingSignalsVisualization from './visualizations/CompetingSignalsVisualization'
import WhatIfVisualization from './visualizations/WhatIfVisualization'
import SignalGraphVisualization from './visualizations/SignalGraphVisualization'
import ExplanationPanel from './ExplanationPanel'
import CritiquePanel from './CritiquePanel'
import UncertaintyPanel from './UncertaintyPanel'
import WhatIfControl from './WhatIfControl'
import AnalystActions from './AnalystActions'
import AuditPanel from './AuditPanel'
import { useWebSocket } from '../hooks/useWebSocket'
import './Dashboard.css'

const API_BASE = '/api/v1'
const MAX_WS_EVENTS = 10
const BLINK_WINDOW_FEATURES = 'width=500,height=700'

interface Decision {
  id: string
  title: string
  priority_score: number
  confidence: number
  uncertainty: number
  reasoning: string
  conflicting_signals?: string[]
  missing_evidence?: string[]
}

interface Signal {
  id: string
  type: string
  value: number
  timestamp?: string
}

interface AnalysisResponse {
  analysis?: {
    ranked_decisions: Decision[]
    confidence?: number
    conflict_score?: number
    missing_evidence?: string[]
    competing_signals?: Signal[]
    risks_if_wrong?: string[]
    alternative_hypotheses?: string[]
  }
  explanation?: string
  risks_if_wrong?: string[]
  alternative_hypotheses?: string[]
  missing_evidence?: string[]
  confidence?: number
  conflict_score?: number
}

interface WhatIfResponse {
  scenario_changes: Record<string, unknown>
  impact_analysis?: Record<string, unknown>
}

interface WebSocketMessage {
  event_type: string
  mode?: string
  incident_id?: string
}

interface IncidentData {
  id: string
  title: string
  priority_score: number
  confidence: number
  conflict_score: number
  impact: number
  urgency: number
}

const INITIAL_DECISIONS: Decision[] = [
  {
    id: '1',
    title: 'Decision A',
    priority_score: 75,
    confidence: 0.8,
    uncertainty: 0.2,
    reasoning: 'High priority'
  },
  {
    id: '2',
    title: 'Decision B',
    priority_score: 60,
    confidence: 0.6,
    uncertainty: 0.4,
    reasoning: 'Medium priority'
  },
  {
    id: '3',
    title: 'Decision C',
    priority_score: 45,
    confidence: 0.5,
    uncertainty: 0.5,
    reasoning: 'Low priority'
  }
]

const INITIAL_SIGNALS: Signal[] = [
  { id: 's1', type: 'market', value: 0.8 },
  { id: 's2', type: 'technical', value: 0.6 },
  { id: 's3', type: 'sentiment', value: 0.4 }
]

function Dashboard() {
  const [decisions, setDecisions] = useState<Decision[]>(INITIAL_DECISIONS)
  const [signals, setSignals] = useState<Signal[]>(INITIAL_SIGNALS)
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null)
  const [whatIfResult, setWhatIfResult] = useState<WhatIfResponse | null>(null)
  const [wsEvents, setWsEvents] = useState<WebSocketMessage[]>([])

  const { isConnected, lastMessage, mode } = useWebSocket()

  useEffect(() => {
    if (!lastMessage) return

    if (lastMessage.event_type === 'connection') {
      // Connection established
    } else if (
      ['incident_created', 'incident_updated', 'audit_created'].includes(
        lastMessage.event_type
      )
    ) {
      setWsEvents((prev) => [lastMessage, ...prev].slice(0, MAX_WS_EVENTS))
    }
  }, [lastMessage])

  const analyzeMutation = useMutation({
    mutationFn: async (data: { decisions: Decision[]; signals: Signal[] }) => {
      const response = await axios.post<AnalysisResponse>(
        `${API_BASE}/decisions/analyze`,
        data
      )
      return response.data
    },
    onSuccess: (data) => {
      setAnalysisResult(data)
      if (data.analysis?.ranked_decisions) {
        setDecisions(data.analysis.ranked_decisions)
      }
    }
  })

  const whatIfMutation = useMutation({
    mutationFn: async (data: {
      base_decisions: Decision[]
      base_signals: Signal[]
      scenario_changes: Record<string, unknown>
    }) => {
      const response = await axios.post<WhatIfResponse>(
        `${API_BASE}/whatif/analyze`,
        data
      )
      return response.data
    },
    onSuccess: (data) => {
      setWhatIfResult(data)
    }
  })

  const handleAnalyze = useCallback(() => {
    analyzeMutation.mutate({ decisions, signals })
  }, [decisions, signals, analyzeMutation])

  const handleWhatIf = useCallback(
    (scenarioChanges: Record<string, unknown>) => {
      whatIfMutation.mutate({
        base_decisions: decisions,
        base_signals: signals,
        scenario_changes: scenarioChanges
      })
    },
    [decisions, signals, whatIfMutation]
  )

  const handleOpenBlink = useCallback(
    (actionType: 'approve_freeze' | 'donate_mission') => {
      const url = `${window.location.origin}/api/v1/blink/demo/${actionType}`
      window.open(url, '_blank', BLINK_WINDOW_FEATURES)
    },
    []
  )

  const handleDecisionsChange = useCallback((value: string) => {
    try {
      setDecisions(JSON.parse(value))
    } catch {
      // Invalid JSON, ignore
    }
  }, [])

  const handleSignalsChange = useCallback((value: string) => {
    try {
      setSignals(JSON.parse(value))
    } catch {
      // Invalid JSON, ignore
    }
  }, [])

  const handleWhatIfRankingChange = useCallback(
    (ranked: IncidentData[]) => {
      // Handle ranking change
    },
    []
  )

  const handleActionComplete = useCallback(
    (action: string, result: unknown) => {
      // Handle action completion
    },
    []
  )

  const handleUncertaintyWhatIf = useCallback((weights: Record<string, number>) => {
    // Handle uncertainty what-if analysis
  }, [])

  const rankedDecisions = analysisResult?.analysis?.ranked_decisions || decisions
  const confidence = analysisResult?.analysis?.confidence ?? analysisResult?.confidence ?? 0.5
  const conflictScore =
    analysisResult?.analysis?.conflict_score ?? analysisResult?.conflict_score ?? 0.5
  const missingEvidenceList =
    analysisResult?.analysis?.missing_evidence ?? analysisResult?.missing_evidence ?? []
  const competingSignals = analysisResult?.analysis?.competing_signals ?? []
  const risks = analysisResult?.risks_if_wrong ?? analysisResult?.analysis?.risks_if_wrong ?? []
  const alternatives =
    analysisResult?.alternative_hypotheses ??
    analysisResult?.analysis?.alternative_hypotheses ??
    []

  const enrichedSignals = signals.map((s) => ({
    ...s,
    confidence: 0.7 + Math.random() * 0.
