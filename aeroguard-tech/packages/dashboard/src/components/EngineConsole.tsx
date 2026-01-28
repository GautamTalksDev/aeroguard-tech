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

export default function EngineConsole() {
  const [decisions, setDecisions] = useState<Decision[]>([
    { id: '1', title: 'Decision A', priority_score: 75, confidence: 0.8, uncertainty: 0.2, reasoning: 'High priority' },
    { id: '2', title: 'Decision B', priority_score: 60, confidence: 0.6, uncertainty: 0.4, reasoning: 'Medium priority' },
    { id: '3', title: 'Decision C', priority_score: 45, confidence: 0.5, uncertainty: 0.5, reasoning: 'Low priority' }
  ])
  
  const [signals, setSignals] = useState<Signal[]>([
    { id: 's1', type: 'market', value: 0.8 },
    { id: 's2', type: 'technical', value: 0.6 },
    { id: 's3', type: 'sentiment', value: 0.4 }
  ])
  
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [whatIfResult, setWhatIfResult] = useState<any>(null)
  const [wsEvents, setWsEvents] = useState<any[]>([])
  
  // WebSocket connection
  const { isConnected, lastMessage, mode } = useWebSocket()
  
  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      if (lastMessage.event_type === 'connection') {
        console.log('WebSocket connected:', lastMessage.mode)
      } else if (lastMessage.event_type === 'incident_created' || 
                 lastMessage.event_type === 'incident_updated' ||
                 lastMessage.event_type === 'audit_created') {
        setWsEvents(prev => [lastMessage, ...prev].slice(0, 10))
      }
    }
  }, [lastMessage])

  const analyzeMutation = useMutation({
    mutationFn: async (data: { decisions: Decision[], signals: Signal[] }) => {
      const response = await axios.post(`${API_BASE}/decisions/analyze`, data)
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
    mutationFn: async (data: any) => {
      const response = await axios.post(`${API_BASE}/whatif/analyze`, data)
      return response.data
    },
    onSuccess: (data) => {
      setWhatIfResult(data)
    }
  })

  const handleAnalyze = () => {
    analyzeMutation.mutate({ decisions, signals })
  }

  const handleWhatIf = (scenarioChanges: any) => {
    whatIfMutation.mutate({
      base_decisions: decisions,
      base_signals: signals,
      scenario_changes: scenarioChanges
    })
  }

  return (
    <div className="app">
      {/* Warning Banner */}
      <div style={{
        background: '#ff5722',
        color: 'white',
        padding: '0.75rem 1.5rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        fontSize: '0.95rem',
        fontWeight: '600',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
        zIndex: 1000
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span>⚠️</span>
          <span>Internal Tool — Not for judges</span>
        </div>
      </div>

      <div className="dashboard-container">
        <div className="dashboard-header">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
            <div>
              <h1>🔧 AeroGuard Engine Console</h1>
              <p>Internal Tool - JSON Input & Analysis</p>
            </div>
            <Link
              to="/"
              style={{
                color: 'white',
                textDecoration: 'none',
                fontSize: '0.9rem',
                padding: '0.5rem 1rem',
                background: 'rgba(255, 255, 255, 0.2)',
                borderRadius: '6px',
                border: '1px solid rgba(255, 255, 255, 0.3)',
                fontWeight: '600',
                transition: 'background 0.2s',
                display: 'inline-block'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = 'rgba(255, 255, 255, 0.3)'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = 'rgba(255, 255, 255, 0.2)'
              }}
            >
              ← Back to Dashboard
            </Link>
          </div>
          <div style={{ marginTop: '0.5rem', fontSize: '0.9rem', opacity: 0.8 }}>
            <span style={{ 
              color: isConnected ? '#4CAF50' : '#f44336',
              marginRight: '1rem'
            }}>
              {isConnected ? '●' : '○'} WebSocket: {isConnected ? 'Connected' : 'Disconnected'}
            </span>
            {mode && mode !== 'unknown' && (
              <span style={{ opacity: 0.7, marginRight: '1rem' }}>
                Mode: {mode === 'change_streams' ? 'Change Streams' : 'Polling'}
              </span>
            )}
          </div>
        </div>

        <div className="controls-panel">
          <h2>Decision Input</h2>
          <div className="form-group">
            <label>Decisions (JSON)</label>
            <textarea
              rows={6}
              value={JSON.stringify(decisions, null, 2)}
              onChange={(e) => {
                try {
                  setDecisions(JSON.parse(e.target.value))
                } catch {}
              }}
            />
          </div>
          <div className="form-group">
            <label>Signals (JSON)</label>
            <textarea
              rows={4}
              value={JSON.stringify(signals, null, 2)}
              onChange={(e) => {
                try {
                  setSignals(JSON.parse(e.target.value))
                } catch {}
              }}
            />
          </div>
          <button onClick={handleAnalyze} disabled={analyzeMutation.isPending}>
            {analyzeMutation.isPending ? 'Analyzing...' : 'Analyze Decisions'}
          </button>
          {analyzeMutation.isError && (
            <div className="error">
              Error: {analyzeMutation.error?.message || 'Analysis failed'}
            </div>
          )}
        </div>

        {analysisResult && (
          <>
            <div className="dashboard-grid">
            <div className="visualization-card">
              <h2>Uncertainty Visualization</h2>
              <UncertaintyVisualization
                decisions={analysisResult.analysis?.ranked_decisions || decisions}
              />
            </div>

            <div className="visualization-card">
              <h2>Uncertainty Panel</h2>
              <UncertaintyPanel
                confidence={analysisResult.analysis?.confidence || analysisResult.confidence || 0.5}
                conflictScore={analysisResult.analysis?.conflict_score || analysisResult.conflict_score || 0.5}
                missingEvidenceCount={analysisResult.analysis?.missing_evidence?.length || analysisResult.missing_evidence?.length || 0}
                missingEvidence={analysisResult.analysis?.missing_evidence || analysisResult.missing_evidence || []}
                decisions={analysisResult.analysis?.ranked_decisions || decisions}
                onWhatIfAnalysis={(weights) => {
                  console.log('What-if analysis with weights:', weights)
                }}
              />
            </div>

              <div className="visualization-card">
                <h2>Competing Signals</h2>
                <CompetingSignalsVisualization
                  signals={analysisResult.analysis?.competing_signals || []}
                  decisions={analysisResult.analysis?.ranked_decisions || decisions}
                />
              </div>
            </div>

            <div className="visualization-card">
              <h2>Signal Graph Network</h2>
              <SignalGraphVisualization
                signals={signals.map(s => ({
                  ...s,
                  confidence: 0.7 + Math.random() * 0.3,
                  severity_hint: Math.abs(s.value || 0),
                  source_trust: 0.5 + Math.random() * 0.5,
                  metadata: {
                    incident_id: `inc_${Math.floor(Math.random() * 3) + 1}`,
                    entity_id: `entity_${Math.floor(Math.random() * 2) + 1}`
                  }
                }))}
              />
            </div>

            <div className="visualization-card">
              <h2>What-If Reprioritization</h2>
              <WhatIfVisualization
                baseResult={analysisResult}
                whatIfResult={whatIfResult}
                onWhatIf={handleWhatIf}
              />
            </div>

            <div className="visualization-card">
              <h2>What-If Weight Control</h2>
              <WhatIfControl
                incidents={analysisResult.analysis?.ranked_decisions || decisions.map(d => ({
                  id: d.id,
                  title: d.title,
                  priority_score: d.priority_score,
                  confidence: d.confidence,
                  conflict_score: analysisResult.analysis?.conflict_score || 0.3,
                  impact: d.priority_score ? d.priority_score / 100 : 0.5,
                  urgency: d.priority_score ? d.priority_score / 100 : 0.5
                }))}
                onRankingChange={(ranked) => {
                  console.log('New ranking:', ranked)
                }}
              />
            </div>

            <div className="visualization-card">
              <h2>Explanation</h2>
              <ExplanationPanel explanation={analysisResult.explanation} />
            </div>

            {((analysisResult.risks_if_wrong || 
               analysisResult.alternative_hypotheses || 
               analysisResult.missing_evidence) ||
              (analysisResult.analysis?.risks_if_wrong || 
               analysisResult.analysis?.alternative_hypotheses || 
               analysisResult.analysis?.missing_evidence)) && (
              <div className="visualization-card">
                <h2>Critique Analysis</h2>
                <CritiquePanel 
                  risks={analysisResult.risks_if_wrong || analysisResult.analysis?.risks_if_wrong || []}
                  alternatives={analysisResult.alternative_hypotheses || analysisResult.analysis?.alternative_hypotheses || []}
                  missingEvidence={analysisResult.missing_evidence || analysisResult.analysis?.missing_evidence || []}
                />
              </div>
            )}

            <div className="visualization-card">
              <h2>Analyst Actions</h2>
              <AnalystActions
                incidentId={analysisResult.analysis?.ranked_decisions?.[0]?.id}
                decisionId={analysisResult.analysis?.ranked_decisions?.[0]?.id}
                walletAddress="DemoAnalyst1111111111111111111111111"
                onActionComplete={(action, result) => {
                  console.log('Action completed:', action, result)
                }}
              />
            </div>

            <div className="visualization-card">
              <h2>Audit Trail</h2>
              <AuditPanel />
            </div>
          </>
        )}

        {!analysisResult && (
          <div className="loading">
            <p>Configure decisions and signals above, then click "Analyze Decisions"</p>
          </div>
        )}
      </div>
    </div>
  )
}

