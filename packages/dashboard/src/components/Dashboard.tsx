import { useState, useEffect } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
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

function Dashboard() {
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
        // Add to events list
        setWsEvents(prev => [lastMessage, ...prev].slice(0, 10)) // Keep last 10
        
        // Refresh data if needed
        if (lastMessage.event_type === 'incident_updated' && analysisResult) {
          // Optionally refresh analysis
          console.log('Incident updated, consider refreshing:', lastMessage.incident_id)
        }
      }
    }
  }, [lastMessage, analysisResult])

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

  const handleOpenBlink = (actionType: 'approve_freeze' | 'donate_mission') => {
    const url = `${window.location.origin}/api/v1/blink/demo/${actionType}`
    window.open(url, '_blank', 'width=500,height=700')
  }

  return (
    <div className="app">
      <div className="dashboard-container">
        <div className="dashboard-header">
          <h1>🛡️ AeroGuard</h1>
          <p>Advanced Analyst Decision-Support System</p>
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
            <div style={{ marginTop: '0.5rem', display: 'flex', gap: '0.5rem' }}>
              <button
                onClick={() => handleOpenBlink('approve_freeze')}
                style={{
                  padding: '0.5rem 1rem',
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontSize: '0.85rem',
                  fontWeight: '600'
                }}
              >
                🛡️ Open Blink: Approve Freeze
              </button>
              <button
                onClick={() => handleOpenBlink('donate_mission')}
                style={{
                  padding: '0.5rem 1rem',
                  background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontSize: '0.85rem',
                  fontWeight: '600'
                }}
              >
                💰 Open Blink: Donate Mission
              </button>
            </div>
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

export default Dashboard

