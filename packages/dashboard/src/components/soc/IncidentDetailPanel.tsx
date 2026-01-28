import React, { useState, useMemo, useEffect } from 'react'
import axios from 'axios'
import AnalystActions from '../AnalystActions'
import { Incident, Evidence, DecisionBundle } from '../../types/soc'
import { normalizeIncident } from '../../utils/incidentNormalizer'
import { updateIncidentStatus as updateIncidentStatusAPI, getDecisionBundlesForIncident } from '../../lib/api'
import SystemRecommendation from './SystemRecommendation'
import GatedActions from './GatedActions'
import DecisionLogViewer from './DecisionLogViewer'
import DemoProofDrawer from './DemoProofDrawer'

interface IncidentDetailPanelProps {
  incident: Incident | null
  onClose?: () => void
  onIncidentUpdate?: (incident: Incident) => void
  useLiveAPI?: boolean // Whether to use live API calls (default: false for Seed Mode)
}

interface ActivityLogEntry {
  id: string
  timestamp: string
  action: string
  message: string
  status?: string
}

export default function IncidentDetailPanel({
  incident,
  onClose,
  onIncidentUpdate,
  useLiveAPI = false
}: IncidentDetailPanelProps) {
  const [activityLog, setActivityLog] = useState<ActivityLogEntry[]>([])
  const [localIncident, setLocalIncident] = useState<Incident | null>(incident)
  const [triageResult, setTriageResult] = useState<any>(null)
  const [loadingTriage, setLoadingTriage] = useState(false)
  const [similarIncidents, setSimilarIncidents] = useState<any[]>([])
  const [loadingSimilar, setLoadingSimilar] = useState(false)
  const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
  const [loadingBundle, setLoadingBundle] = useState(false)
  const [bundleError, setBundleError] = useState<string | null>(null)
  const [decisionLogs, setDecisionLogs] = useState<any[]>([])
  const [loadingLogs, setLoadingLogs] = useState(false)

  // Update local incident when prop changes
  React.useEffect(() => {
    setLocalIncident(incident)
  }, [incident])

  // Normalize incident - must be declared before useEffect that uses it
  const normalizedIncident = useMemo(() => {
    return localIncident ? normalizeIncident(localIncident) : null
  }, [localIncident])

  // Fetch decision bundle and logs for incident
  useEffect(() => {
    const fetchData = async () => {
      if (!normalizedIncident || !useLiveAPI) {
        setDecisionBundle(null)
        setDecisionLogs([])
        return
      }

      const incidentId = normalizedIncident.incident_id || normalizedIncident.id

      // Fetch decision bundle
      setLoadingBundle(true)
      setBundleError(null)
      try {
        const bundles = await getDecisionBundlesForIncident(incidentId, 1)
        if (bundles && bundles.length > 0) {
          setDecisionBundle(bundles[0]) // Get most recent bundle
        } else {
          setDecisionBundle(null)
        }
      } catch (error: any) {
        console.error('Failed to fetch decision bundle:', error)
        setBundleError(error.message)
        setDecisionBundle(null)
      } finally {
        setLoadingBundle(false)
      }

      // Fetch decision logs from incident endpoint
      setLoadingLogs(true)
      try {
        const response = await axios.get(`/api/v1/incidents/${incidentId}`)
        if (response.data && response.data.decision_logs) {
          setDecisionLogs(response.data.decision_logs)
        }
      } catch (error: any) {
        console.error('Failed to fetch decision logs:', error)
        setDecisionLogs([])
      } finally {
        setLoadingLogs(false)
      }
    }

    fetchData()
  }, [normalizedIncident?.id, useLiveAPI])

  const addActivityLog = (action: string, message: string, status?: string) => {
    const entry: ActivityLogEntry = {
      id: `log_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date().toISOString(),
      action,
      message,
      status
    }
    setActivityLog(prev => [entry, ...prev])
  }

  const updateIncidentStatus = async (newStatus: Incident['status']) => {
    if (!normalizedIncident) return
    
    // Optimistically update local state
    const updated = {
      ...normalizedIncident,
      status: newStatus
    }
    setLocalIncident(updated)
    
    // If using live API, also update on backend
    if (useLiveAPI) {
      try {
        const apiUpdated = await updateIncidentStatusAPI(normalizedIncident.id, newStatus)
        // Update with server response
        setLocalIncident(apiUpdated)
        if (onIncidentUpdate) {
          onIncidentUpdate(apiUpdated)
        }
      } catch (error: any) {
        console.error('Failed to update incident status on server:', error)
        // Revert to previous state on error
        setLocalIncident(normalizedIncident)
        // Still notify parent of local update for UI feedback
        if (onIncidentUpdate) {
          onIncidentUpdate(updated)
        }
      }
    } else {
      // Seed Mode: just update locally
      if (onIncidentUpdate) {
        onIncidentUpdate(updated)
      }
    }
  }

  const handleRequestMoreEvidence = async () => {
    addActivityLog(
      'request_evidence',
      'Requested additional evidence for investigation',
      normalizedIncident?.status
    )
    await updateIncidentStatus('triaging')
  }

  const handleDispatchResponder = async () => {
    addActivityLog(
      'dispatch',
      'Dispatched responder to incident location',
      'dispatched'
    )
    await updateIncidentStatus('dispatched')
  }

  const handleFreezeDonationFlow = async () => {
    addActivityLog(
      'freeze',
      'Froze donation flow pending investigation',
      'flagged'
    )
    await updateIncidentStatus('flagged')
  }

  if (!normalizedIncident) {
    return (
      <div style={{
        height: '100%',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#f9fafb',
        color: '#6b7280'
      }}>
        <div style={{ textAlign: 'center', padding: 'var(--spacing-2xl)' }}>
          <div style={{ fontSize: '4rem', marginBottom: 'var(--spacing-lg)', opacity: 0.3 }}>
            📋
          </div>
          <p style={{ fontSize: 'var(--font-size-base)', margin: 0, fontWeight: '500' }}>
            Select an incident to view details
          </p>
        </div>
      </div>
    )
  }

  const handleRunTriage = async () => {
    if (!normalizedIncident) return
    
    const signals = normalizedIncident.signals || []
    if (signals.length === 0) {
      alert('No signals available for triage')
      return
    }

    setLoadingTriage(true)
    try {
      const incidentId = normalizedIncident.incident_id || normalizedIncident.id
      const response = await axios.post('/api/v1/triage/triage/request', {
        request_id: `triage_${incidentId}`,
        signals: signals,
        context: {
          timeframe: 'realtime',
          domain: 'security',
          priority: normalizedIncident.priorityScore >= 75 ? 'high' : 'medium'
        }
      })
      setTriageResult(response.data)
    } catch (error: any) {
      console.error('Triage error:', error)
      alert(`Triage failed: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoadingTriage(false)
    }
  }

  const handleFindSimilar = async () => {
    if (!normalizedIncident) return
    
    setLoadingSimilar(true)
    try {
      const incidentId = normalizedIncident.incident_id || normalizedIncident.id
      const response = await axios.get(`/api/v1/incidents/${incidentId}/similar?k=5`)
      setSimilarIncidents(response.data.similar_incidents || [])
    } catch (error: any) {
      console.error('Similar incidents error:', error)
      alert(`Failed to find similar incidents: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoadingSimilar(false)
    }
  }

  return (
    <div style={{
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      background: 'white',
      overflow: 'hidden'
    }}>
      {/* Header */}
      <div style={{
        padding: 'var(--spacing-lg) var(--spacing-xl)',
        borderBottom: '1px solid #e5e7eb',
        background: '#ffffff',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        boxShadow: 'var(--shadow-sm)'
      }}>
        <h2 style={{
          margin: 0,
          fontSize: 'var(--font-size-xl)',
          fontWeight: '600',
          color: '#1a1a1a',
          letterSpacing: '-0.01em'
        }}>
          📄 Incident Details
        </h2>
        {onClose && (
          <button
            onClick={onClose}
            style={{
              background: 'none',
              border: 'none',
              fontSize: '1.5rem',
              cursor: 'pointer',
              color: '#666',
              padding: '0.25rem 0.5rem',
              lineHeight: 1
            }}
          >
            ×
          </button>
        )}
      </div>

      {/* Content */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: 'var(--spacing-xl)',
        background: '#f9fafb'
      }}>
        {/* Title + Status */}
        <div style={{ marginBottom: '1.5rem' }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
            marginBottom: '0.75rem'
          }}>
            <h3 style={{
              margin: 0,
              fontSize: 'var(--font-size-xl)',
              fontWeight: '600',
              color: '#1a1a1a',
              flex: 1,
              lineHeight: '1.4',
              letterSpacing: '-0.01em'
            }}>
              {normalizedIncident.title}
            </h3>
            <span style={{
              padding: '0.4rem 0.8rem',
              borderRadius: '16px',
              fontSize: '0.75rem',
              fontWeight: '600',
              background: normalizedIncident.status === 'resolved' ? '#e8f5e9' :
                          normalizedIncident.status === 'flagged' ? '#ffebee' :
                          normalizedIncident.status === 'dispatched' ? '#e3f2fd' :
                          normalizedIncident.status === 'triaging' ? '#fff3e0' : '#f5f5f5',
              color: normalizedIncident.status === 'resolved' ? '#2e7d32' :
                     normalizedIncident.status === 'flagged' ? '#c62828' :
                     normalizedIncident.status === 'dispatched' ? '#1565c0' :
                     normalizedIncident.status === 'triaging' ? '#e65100' : '#666',
              textTransform: 'capitalize',
              whiteSpace: 'nowrap',
              marginLeft: '1rem'
            }}>
              {normalizedIncident.status}
            </span>
          </div>
          <div style={{
            fontSize: '0.8rem',
            color: '#999',
            fontFamily: 'monospace'
          }}>
            {normalizedIncident.id}
          </div>
        </div>

        {/* Priority Score + Confidence */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: '1rem',
          marginBottom: '1.5rem'
        }}>
          <div style={{
            padding: 'var(--spacing-lg)',
            background: 'linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%)',
            borderRadius: 'var(--border-radius-lg)',
            textAlign: 'center',
            boxShadow: 'var(--shadow-sm)',
            border: '1px solid #ffcc80'
          }}>
            <div style={{
              fontSize: '0.75rem',
              color: '#666',
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Priority Score
            </div>
            <div style={{
              fontSize: '2rem',
              fontWeight: '700',
              color: '#f57c00',
              lineHeight: 1
            }}>
              {normalizedIncident.priorityScore}
            </div>
            <div style={{
              fontSize: '0.75rem',
              color: '#999',
              marginTop: '0.25rem'
            }}>
              / 100
            </div>
          </div>
          <div style={{
            padding: 'var(--spacing-lg)',
            background: 'linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)',
            borderRadius: 'var(--border-radius-lg)',
            textAlign: 'center',
            boxShadow: 'var(--shadow-sm)',
            border: '1px solid #90caf9'
          }}>
            <div style={{
              fontSize: '0.75rem',
              color: '#666',
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Confidence
            </div>
            <div style={{
              fontSize: '2rem',
              fontWeight: '700',
              color: '#1976d2',
              lineHeight: 1
            }}>
              {Math.round(normalizedIncident.confidence * 100)}%
            </div>
            <div style={{
              width: '100%',
              height: '4px',
              background: '#e0e0e0',
              borderRadius: '2px',
              marginTop: '0.5rem',
              overflow: 'hidden'
            }}>
              <div style={{
                width: `${Math.round(normalizedIncident.confidence * 100)}%`,
                height: '100%',
                background: '#1976d2',
                borderRadius: '2px'
              }} />
            </div>
          </div>
        </div>

        {/* System Recommendation - Show at top */}
        {useLiveAPI && decisionBundle && decisionBundle.incidentAnalysis && (
          <div style={{ marginBottom: '1.5rem' }}>
            <SystemRecommendation bundle={decisionBundle} />
          </div>
        )}

        {/* Loading Bundle */}
        {useLiveAPI && loadingBundle && (
          <div style={{ 
            padding: '1rem', 
            textAlign: 'center', 
            color: '#666',
            marginBottom: '1.5rem'
          }}>
            Loading decision bundle...
          </div>
        )}

        {/* Bundle Error */}
        {useLiveAPI && bundleError && (
          <div style={{ 
            padding: '1rem', 
            background: '#ffebee',
            color: '#c62828',
            borderRadius: '8px',
            marginBottom: '1.5rem',
            fontSize: '0.9rem'
          }}>
            ⚠️ Failed to load decision bundle: {bundleError}
          </div>
        )}

        {/* Gated Actions */}
        {useLiveAPI && decisionBundle && (
          <div style={{ marginBottom: '1.5rem' }}>
            <GatedActions
              bundle={decisionBundle}
              incidentId={normalizedIncident.incident_id || normalizedIncident.id}
              walletAddress="DemoAnalyst1111111111111111111111111"
              onActionComplete={() => {
                // Refresh incident data
                if (onIncidentUpdate && normalizedIncident) {
                  // Trigger refetch by updating local state
                  const updated = { ...normalizedIncident }
                  onIncidentUpdate(updated)
                }
                // Refetch decision logs
                const incidentId = normalizedIncident?.incident_id || normalizedIncident?.id
                if (incidentId) {
                  axios.get(`/api/v1/incidents/${incidentId}`)
                    .then(response => {
                      if (response.data && response.data.decision_logs) {
                        setDecisionLogs(response.data.decision_logs)
                      }
                    })
                    .catch(err => console.error('Failed to refresh decision logs:', err))
                }
              }}
              onError={(error) => {
                setBundleError(error)
                setTimeout(() => setBundleError(null), 5000)
              }}
            />
          </div>
        )}

        {/* Decision Log Viewer */}
        {useLiveAPI && decisionLogs.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <DecisionLogViewer
              logEntries={decisionLogs}
              incidentId={normalizedIncident?.incident_id || normalizedIncident?.id}
            />
          </div>
        )}
        {useLiveAPI && loadingLogs && (
          <div style={{
            padding: '1rem',
            textAlign: 'center',
            color: '#666',
            marginBottom: '1.5rem'
          }}>
            Loading decision logs...
          </div>
        )}

        {/* Why It Matters */}
        {normalizedIncident.explanation && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{
              margin: '0 0 var(--spacing-md) 0',
              fontSize: 'var(--font-size-lg)',
              fontWeight: '600',
              color: '#1a1a1a',
              display: 'flex',
              alignItems: 'center',
              gap: 'var(--spacing-sm)'
            }}>
              💡 Why It Matters
            </h4>
            <p style={{
              fontSize: 'var(--font-size-base)',
              color: '#374151',
              lineHeight: '1.6',
              margin: 0,
              padding: 'var(--spacing-lg)',
              background: 'white',
              borderRadius: 'var(--border-radius-md)',
              borderLeft: '4px solid #667eea',
              boxShadow: 'var(--shadow-sm)'
            }}>
              {normalizedIncident.explanation}
            </p>
          </div>
        )}


        {/* Legacy Action Buttons (only show in seed mode or if no decision bundle) */}
        {(!useLiveAPI || !decisionBundle) && (
          <div style={{ marginBottom: '1.5rem' }}>
            <button
              onClick={handleRequestMoreEvidence}
              aria-label="Request more evidence"
              style={{
                width: '100%',
                padding: 'var(--spacing-md) var(--spacing-lg)',
                background: '#667eea',
                color: 'white',
                border: 'none',
                borderRadius: 'var(--border-radius-md)',
                fontSize: 'var(--font-size-base)',
                fontWeight: '600',
                cursor: 'pointer',
                marginBottom: 'var(--spacing-sm)',
                transition: 'all 0.2s ease',
                boxShadow: 'var(--shadow-sm)'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = '#5568d3'
                e.currentTarget.style.boxShadow = 'var(--shadow-md)'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = '#667eea'
                e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
              }}
            >
              📋 Request More Evidence
            </button>
            <button
              onClick={handleDispatchResponder}
              aria-label="Dispatch responder"
              style={{
                width: '100%',
                padding: 'var(--spacing-md) var(--spacing-lg)',
                background: '#2196f3',
                color: 'white',
                border: 'none',
                borderRadius: 'var(--border-radius-md)',
                fontSize: 'var(--font-size-base)',
                fontWeight: '600',
                cursor: 'pointer',
                marginBottom: 'var(--spacing-sm)',
                transition: 'all 0.2s ease',
                boxShadow: 'var(--shadow-sm)'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = '#1976d2'
                e.currentTarget.style.boxShadow = 'var(--shadow-md)'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = '#2196f3'
                e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
              }}
            >
              🚨 Dispatch Responder
            </button>
            <button
              onClick={handleFreezeDonationFlow}
              aria-label="Freeze donation flow"
              style={{
                width: '100%',
                padding: 'var(--spacing-md) var(--spacing-lg)',
                background: '#f44336',
                color: 'white',
                border: 'none',
                borderRadius: 'var(--border-radius-md)',
                fontSize: 'var(--font-size-base)',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: 'var(--shadow-sm)'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = '#d32f2f'
                e.currentTarget.style.boxShadow = 'var(--shadow-md)'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = '#f44336'
                e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
              }}
            >
              ⏸️ Freeze Donation Flow
            </button>
          </div>
        )}

        {/* Activity Log */}
        {activityLog.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{
              margin: '0 0 0.75rem 0',
              fontSize: '0.95rem',
              fontWeight: '600',
              color: '#333'
            }}>
              Activity Log
            </h4>
            <div style={{
              maxHeight: '200px',
              overflowY: 'auto',
              background: '#f9f9f9',
              borderRadius: '6px',
              padding: '0.75rem'
            }}>
              {activityLog.map((entry) => (
                <div
                  key={entry.id}
                  style={{
                    padding: '0.75rem',
                    background: 'white',
                    borderRadius: '4px',
                    marginBottom: '0.5rem',
                    borderLeft: '3px solid #667eea',
                    fontSize: '0.85rem'
                  }}
                >
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    marginBottom: '0.25rem'
                  }}>
                    <span style={{
                      fontWeight: '600',
                      color: '#333',
                      textTransform: 'capitalize'
                    }}>
                      {entry.action.replace('_', ' ')}
                    </span>
                    <span style={{
                      fontSize: '0.75rem',
                      color: '#999'
                    }}>
                      {new Date(entry.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <div style={{
                    color: '#666',
                    fontSize: '0.8rem',
                    marginBottom: '0.25rem'
                  }}>
                    {entry.message}
                  </div>
                  {entry.status && (
                    <div style={{
                      display: 'inline-block',
                      padding: '0.2rem 0.5rem',
                      borderRadius: '4px',
                      fontSize: '0.7rem',
                      fontWeight: '600',
                      background: entry.status === 'resolved' ? '#e8f5e9' :
                                  entry.status === 'flagged' ? '#ffebee' :
                                  entry.status === 'dispatched' ? '#e3f2fd' :
                                  entry.status === 'triaging' ? '#fff3e0' : '#f5f5f5',
                      color: entry.status === 'resolved' ? '#2e7d32' :
                             entry.status === 'flagged' ? '#c62828' :
                             entry.status === 'dispatched' ? '#1565c0' :
                             entry.status === 'triaging' ? '#e65100' : '#666',
                      textTransform: 'capitalize',
                      marginTop: '0.25rem'
                    }}>
                      Status: {entry.status}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Triage Result */}
        {triageResult && (
          <div style={{
            marginBottom: '1.5rem',
            padding: '1rem',
            background: '#f5f5f5',
            borderRadius: '6px'
          }}>
            <h4 style={{
              margin: '0 0 0.75rem 0',
              fontSize: '0.95rem',
              fontWeight: '600'
            }}>
              Triage Analysis
            </h4>
            <div style={{ fontSize: '0.85rem', marginBottom: '0.5rem' }}>
              <strong>Confidence:</strong> {Math.round(triageResult.confidence * 100)}%
            </div>
            <div style={{ fontSize: '0.85rem', marginBottom: '0.5rem' }}>
              <strong>Conflict Score:</strong> {Math.round(triageResult.conflict_score * 100)}%
            </div>
            {triageResult.hypotheses && triageResult.hypotheses.length > 0 && (
              <div style={{ marginTop: '0.75rem' }}>
                <strong style={{ fontSize: '0.85rem' }}>Hypotheses:</strong>
                <ul style={{
                  margin: '0.5rem 0 0 1.5rem',
                  padding: 0,
                  fontSize: '0.85rem'
                }}>
                  {triageResult.hypotheses.slice(0, 3).map((hyp: any, idx: number) => (
                    <li key={idx} style={{ marginBottom: '0.25rem' }}>
                      {hyp.description || hyp}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* Similar Incidents */}
        {similarIncidents.length > 0 && (
          <div style={{
            marginBottom: '1.5rem',
            padding: '1rem',
            background: '#f5f5f5',
            borderRadius: '6px'
          }}>
            <h4 style={{
              margin: '0 0 0.75rem 0',
              fontSize: '0.95rem',
              fontWeight: '600'
            }}>
              Similar Incidents ({similarIncidents.length})
            </h4>
            {similarIncidents.map((similar, idx) => (
              <div
                key={idx}
                style={{
                  padding: '0.75rem',
                  background: 'white',
                  borderRadius: '4px',
                  marginBottom: '0.5rem',
                  fontSize: '0.85rem'
                }}
              >
                <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>
                  {similar.incident_id}
                </div>
                <div style={{ color: '#666', fontSize: '0.8rem' }}>
                  Similarity: {Math.round(similar.similarity_score * 100)}%
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Evidence Section */}
        <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{
              margin: '0 0 var(--spacing-md) 0',
              fontSize: 'var(--font-size-lg)',
              fontWeight: '600',
              color: '#1a1a1a',
              display: 'flex',
              alignItems: 'center',
              gap: 'var(--spacing-sm)'
            }}>
              🔍 Evidence
            {normalizedIncident.evidence && normalizedIncident.evidence.length > 0 && (
              <span style={{ fontWeight: '400', color: '#666', marginLeft: '0.5rem' }}>
                ({normalizedIncident.evidence.length})
              </span>
            )}
          </h4>

          {/* Image Placeholder or Image */}
          <div style={{
            marginBottom: '1rem',
            borderRadius: '8px',
            overflow: 'hidden',
            background: '#f5f5f5',
            border: '1px solid #e0e0e0',
            minHeight: '200px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            {normalizedIncident.evidence && normalizedIncident.evidence.length > 0 && 
             normalizedIncident.evidence[0].imageUrl ? (
              <img
                src={normalizedIncident.evidence[0].imageUrl}
                alt="Evidence"
                style={{
                  maxWidth: '100%',
                  maxHeight: '300px',
                  objectFit: 'contain'
                }}
              />
            ) : (
              <div style={{
                textAlign: 'center',
                color: '#999',
                padding: '2rem'
              }}>
                <div style={{ fontSize: '3rem', marginBottom: '0.5rem', opacity: 0.3 }}>
                  📷
                </div>
                <div style={{ fontSize: '0.85rem' }}>No image available</div>
              </div>
            )}
          </div>

          {/* Sensor Readings as Chips */}
          {normalizedIncident.evidence && normalizedIncident.evidence.length > 0 && 
           normalizedIncident.evidence[0].sensorReadings && (
            <div style={{ marginBottom: '1rem' }}>
              <div style={{
                fontSize: '0.85rem',
                color: '#666',
                marginBottom: '0.5rem',
                fontWeight: '500'
              }}>
                Sensor Readings
              </div>
              <div style={{
                display: 'flex',
                flexWrap: 'wrap',
                gap: '0.5rem'
              }}>
                {Object.entries(normalizedIncident.evidence[0].sensorReadings).map(([key, value]) => (
                  <div
                    key={key}
                    style={{
                      padding: '0.5rem 0.75rem',
                      background: '#e3f2fd',
                      borderRadius: '16px',
                      fontSize: '0.8rem',
                      border: '1px solid #bbdefb'
                    }}
                  >
                    <span style={{ fontWeight: '600', color: '#1976d2' }}>{key}:</span>{' '}
                    <span style={{ color: '#333' }}>
                      {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Timeline */}
          <div>
            <div style={{
              fontSize: '0.85rem',
              color: '#666',
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Timeline
            </div>
            <div style={{
              borderLeft: '2px solid #e0e0e0',
              paddingLeft: '1rem',
              marginLeft: '0.5rem'
            }}>
              {/* Created At */}
              <div style={{
                marginBottom: '1rem',
                position: 'relative'
              }}>
                <div style={{
                  position: 'absolute',
                  left: '-1.5rem',
                  top: '0.25rem',
                  width: '10px',
                  height: '10px',
                  borderRadius: '50%',
                  background: '#4caf50',
                  border: '2px solid white',
                  boxShadow: '0 0 0 2px #4caf50'
                }} />
                <div style={{
                  fontSize: '0.8rem',
                  color: '#999',
                  marginBottom: '0.25rem'
                }}>
                  {new Date(normalizedIncident.createdAt).toLocaleString()}
                </div>
                <div style={{
                  fontSize: '0.85rem',
                  color: '#333',
                  fontWeight: '500'
                }}>
                  Incident Created
                </div>
              </div>

              {/* Event Markers from Evidence */}
              {normalizedIncident.evidence && normalizedIncident.evidence.map((evidence, idx) => {
                if (!evidence.timestamp) return null
                return (
                  <div
                    key={evidence.id || idx}
                    style={{
                      marginBottom: '1rem',
                      position: 'relative'
                    }}
                  >
                    <div style={{
                      position: 'absolute',
                      left: '-1.5rem',
                      top: '0.25rem',
                      width: '10px',
                      height: '10px',
                      borderRadius: '50%',
                      background: '#2196f3',
                      border: '2px solid white',
                      boxShadow: '0 0 0 2px #2196f3'
                    }} />
                    <div style={{
                      fontSize: '0.8rem',
                      color: '#999',
                      marginBottom: '0.25rem'
                    }}>
                      {new Date(evidence.timestamp).toLocaleString()}
                    </div>
                    <div style={{
                      fontSize: '0.85rem',
                      color: '#333',
                      fontWeight: '500'
                    }}>
                      {evidence.source || 'Evidence'} Recorded
                    </div>
                    {evidence.notes && (
                      <div style={{
                        fontSize: '0.8rem',
                        color: '#666',
                        marginTop: '0.25rem',
                        fontStyle: 'italic'
                      }}>
                        {evidence.notes}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </div>
        </div>

        {/* Signals */}
        {normalizedIncident.signals && normalizedIncident.signals.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{
              margin: '0 0 0.75rem 0',
              fontSize: '0.95rem',
              fontWeight: '600'
            }}>
              Signals ({normalizedIncident.signals.length})
            </h4>
            <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
              {normalizedIncident.signals.map((signal, idx) => (
                <div
                  key={idx}
                  style={{
                    padding: '0.75rem',
                    background: '#f9f9f9',
                    borderRadius: '4px',
                    marginBottom: '0.5rem',
                    fontSize: '0.85rem'
                  }}
                >
                  <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>
                    {signal.signal_id}
                  </div>
                  <div style={{ color: '#666', fontSize: '0.8rem' }}>
                    Type: {signal.signal_type} | Value: {signal.value} | Source: {signal.source}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Missing Evidence */}
        {normalizedIncident.missing_evidence && normalizedIncident.missing_evidence.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{
              margin: '0 0 0.75rem 0',
              fontSize: '0.95rem',
              fontWeight: '600'
            }}>
              Missing Evidence
            </h4>
            {normalizedIncident.missing_evidence.map((evidence: any, idx: number) => (
              <div
                key={idx}
                style={{
                  padding: '0.75rem',
                  background: '#fff3e0',
                  borderRadius: '4px',
                  marginBottom: '0.5rem',
                  fontSize: '0.85rem'
                }}
              >
                <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>
                  {evidence.evidence_type}
                </div>
                <div style={{ color: '#666', fontSize: '0.8rem' }}>
                  {evidence.description}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Analyst Actions */}
        <div style={{ marginTop: '1.5rem' }}>
          <AnalystActions
            incidentId={normalizedIncident.incident_id || normalizedIncident.id}
            decisionId={normalizedIncident.incident_id || normalizedIncident.id}
            walletAddress="DemoAnalyst1111111111111111111111111"
            onActionComplete={(action, result) => {
              console.log('Action completed:', action, result)
            }}
          />
        </div>
      </div>

      {/* Demo Proof Drawer */}
      <DemoProofDrawer
        bundle={decisionBundle}
        incidentId={normalizedIncident.incident_id || normalizedIncident.id}
      />
    </div>
  )
}

