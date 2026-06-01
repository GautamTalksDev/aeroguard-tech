import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import axios from 'axios'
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
const DEMO_WALLET_ADDRESS = 'DemoAnalyst1111111111111111111111111'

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

interface WebSocketEvent {
  event_type: string
  mode?: string
  [key: string]: unknown
}

interface AnalysisResponse {
  analysis?: {
    ranked_decisions?: Decision[]
    confidence?: number
    conflict_score?: number
    missing_evidence?: string[]
    competing_signals?: Signal[]
    risks_if_wrong?: string[]
    alternative_hypotheses?: string[]
  }
  confidence?: number
  conflict_score?: number
  missing_evidence?: string[]
  risks_if_wrong?: string[]
  alternative_hypotheses?: string[]
  explanation?: string
  [key: string]: unknown
}

interface WhatIfScenarioChanges {
  [key: string]: unknown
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

export default function EngineConsole() {
  const [decisions, setDecisions] = useState<Decision[]>(INITIAL_DECISIONS)
  const [signals, setSignals] = useState<Signal[]>(INITIAL_SIGNALS)
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null)
  const [whatIfResult, setWhatIfResult] = useState<AnalysisResponse | null>(null)
  const [wsEvents, setWsEvents] = useState<WebSocketEvent[]>([])

  const { isConnected, lastMessage, mode } = useWebSocket()

  useEffect(() => {
    if (lastMessage) {
      if (
        lastMessage.event_type === 'incident_created' ||
        lastMessage.event_type === 'incident_updated' ||
        lastMessage.event_type === 'audit_created'
      ) {
        setWsEvents((prev) => [lastMessage, ...prev].slice(0, MAX_WS_EVENTS))
      }
    }
  }, [lastMessage])

  const analyzeMutation = useMutation({
    mutationFn: async (data: { decisions: Decision[]; signals: Signal[] }) => {
      const response = await axios.post(`${API_BASE}/decisions/analyze`, data)
      return response.data as AnalysisResponse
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
      scenario_changes: WhatIfScenarioChanges
    }) => {
      const response = await axios.post(`${API_BASE}/whatif/analyze`, data)
      return response.data as AnalysisResponse
    },
    onSuccess: (data) => {
      setWhatIfResult(data)
    }
  })

  const handleAnalyze = () => {
    analyzeMutation.mutate({ decisions, signals })
  }

  const handleWhatIf = (scenarioChanges: WhatIfScenarioChanges) => {
    whatIfMutation.mutate({
      base_decisions: decisions,
      base_signals: signals,
      scenario_changes: scenarioChanges
    })
  }

  const handleJsonChange = (value: string, setter: (value: Decision[] | Signal[]) => void) => {
    try {
      setter(JSON.parse(value))
    } catch {
      // Invalid JSON, silently ignore to allow user to continue typing
    }
  }

  const getRankedDecisions = () => analysisResult?.analysis?.ranked_decisions || decisions

  const getConflictScore = () =>
    analysisResult?.analysis?.conflict_score ?? analysisResult?.conflict_score ?? 0.5

  const getMissingEvidence = () =>
    analysisResult?.analysis?.missing_evidence ?? analysisResult?.missing_evidence ?? []

  const getRisks = () =>
    analysisResult?.analysis?.risks_if_wrong ?? analysisResult?.risks_if_wrong ?? []

  const getAlternatives = () =>
    analysisResult?.analysis?.alternative_hypotheses ??
    analysisResult?.alternative_hypotheses ??
    []

  const hasCritiqueData = () => {
    const risks = getRisks()
    const alternatives = getAlternatives()
    const missing = getMissingEvidence()
    return risks.length > 0 || alternatives.length > 0 || missing.length > 0
  }

  const buildIncidentData = () =>
    getRankedDecisions().map((d) => ({
      id: d.id,
      title: d.title,
      priority_score: d.priority_score,
      confidence: d.confidence,
      conflict_score: getConflictScore(),
      impact: d.priority_score ? d.priority_score / 100 : 0.5,
      urgency: d.priority_score ? d.priority_score / 100 : 0.5
    }))

  const buildSignalGraphData = () =>
    signals.map((s) => ({
      ...s,
      confidence: 0.7 + Math.random() * 0.3,
      severity_hint: Math.abs(s.value ?? 0),
      source_trust: 0.5 + Math.random() * 0.5,
      metadata: {
        incident_id: `inc_${Math.floor(Math.random() * 3) + 1}`,
        entity_id: `entity_${Math.floor(Math.random() * 2) + 1}`
      }
    }))

  const firstDecisionId = getRankedDecisions()[0]?.id

  return (
    <div className="app">
      {/* Warning Banner */}
      <div
        style={{
