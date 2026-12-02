import React, { useState, useCallback } from 'react'
import axios, { AxiosError } from 'axios'
import AnalystActions from './AnalystActions'

export interface Signal {
  signal_id: string
  signal_type: string
  value: string | number
  source: string
}

export interface Evidence {
  evidence_type: string
  description: string
}

export interface Hypothesis {
  description?: string
}

export interface Incident {
  incident_id: string
  title: string
  description?: string
  priority_score: number
  conflict_score: number
  confidence: number
  signals?: Signal[]
  missing_evidence?: Evidence[]
  hypotheses?: Hypothesis[]
  key_signals?: Signal[]
}

interface TriageResult {
  confidence: number
  conflict_score: number
  hypotheses?: Hypothesis[]
}

interface SimilarIncident {
  incident_id: string
  similarity_score: number
}

interface IncidentDetailDrawerProps {
  incident: Incident | null
  onClose: () => void
  onTriageComplete?: (result: TriageResult) => void
}

const PRIORITY_THRESHOLD = 0.7
const SIMILAR_INCIDENTS_LIMIT = 5
const HYPOTHESES_DISPLAY_LIMIT = 3
const DEMO_WALLET_ADDRESS = 'DemoAnalyst1111111111111111111111111'

export default function IncidentDetailDrawer({
  incident,
  onClose,
  onTriageComplete
}: IncidentDetailDrawerProps) {
  const [triageResult, setTriageResult] = useState<TriageResult | null>(null)
  const [loadingTriage, setLoadingTriage] = useState(false)
  const [similarIncidents, setSimilarIncidents] = useState<SimilarIncident[]>([])
  const [loadingSimilar, setLoadingSimilar] = useState(false)

  if (!incident) return null

  const getErrorMessage = (error: unknown): string => {
    if (axios.isAxiosError(error)) {
      return error.response?.data?.detail || error.message
    }
    return error instanceof Error ? error.message : 'Unknown error occurred'
  }

  const handleRunTriage = useCallback(async () => {
    if (!incident.signals || incident.signals.length === 0) {
      alert('No signals available for triage')
      return
    }

    setLoadingTriage(true)
    try {
      const response = await axios.post<TriageResult>('/api/v1/triage/triage/request', {
        request_id: `triage_${incident.incident_id}`,
        signals: incident.signals,
        context: {
          timeframe: 'realtime',
          domain: 'security',
          priority: incident.priority_score >= PRIORITY_THRESHOLD ? 'high' : 'medium'
        }
      })
      setTriageResult(response.data)
      onTriageComplete?.(response.data)
    } catch (error) {
      alert(`Triage failed: ${getErrorMessage(error)}`)
    } finally {
      setLoadingTriage(false)
    }
  }, [incident, onTriageComplete])

  const handleFindSimilar = useCallback(async () => {
    setLoadingSimilar(true)
    try {
      const response = await axios.get<{ similar_incidents: SimilarIncident[] }>(
        `/api/v1/incidents/${incident.incident_id}/similar?k=${SIMILAR_INCIDENTS_LIMIT}`
      )
      setSimilarIncidents(response.data.similar_incidents || [])
    } catch (error) {
      alert(`Failed to find similar incidents: ${getErrorMessage(error)}`)
    } finally {
      setLoadingSimilar(false)
    }
  }, [incident.incident_id])

  const handleAnalystActionComplete = useCallback(
    (action: string, result: unknown) => {
      // Action completed successfully - no logging needed in production
    },
    []
  )

  return (
    <>
      {/* Backdrop */}
      <div
        onClick={onClose}
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.3)',
          zIndex: 999
        }}
      />
      {/* Drawer */}
      <div
        style={{
          position: 'fixed',
          right: 0,
          top: 0,
          bottom: 0,
          width: '450px',
          background: 'white',
          boxShadow: '-2px 0 8px rgba(0,0,0,0.1)',
          zIndex: 1000,
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden'
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: '1rem',
            borderBottom: '1px solid #ddd',
            background: '#f5f5f5',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}
        >
          <h2 style={{ margin: 0, fontSize: '1.25rem', fontWeight: '600' }}>
            Incident Details
          </h2>
          <button
            onClick={onClose}
            style={{
              background: 'none',
              border: 'none',
              fontSize: '1.5rem',
              cursor: 'pointer',
              color: '#666',
              padding: '0.25rem 0.5rem'
            }}
            aria-label="Close drawer"
          >
            ×
          </button>
        </div>

        {/* Content */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '1rem'
          }}
        >
          {/* Incident Info */}
          <div style={{ marginBottom: '1.5rem' }}>
            <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '0.5rem' }}>
              {incident.incident_id}
            </div>
            <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.1rem', fontWeight: '600' }}>
              {incident.title}
            </h3>
            {incident.description && (
              <p style={{ fontSize: '0.9rem', color: '#666', lineHeight: '1.5' }}>
                {incident.description}
              </p>
            )}
          </div>

          {/* Metrics */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 1fr)',
              gap: '0.75rem',
              marginBottom: '1.5rem'
            }}
          >
            <div
              style={{
                padding: '0.75rem',
                background: '#fff3e0',
                borderRadius: '6px',
                textAlign: 'center'
              }}
            >
              <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.25rem' }}>
                Priority
              </div>
              <div style={{ fontSize: '1.25rem', fontWeight: '600', color: '#f57c00' }}>
                {Math.round(incident.priority_score * 100)}%
              </div>
            </div>
            <div
              style={{
                padding: '0.75rem',
                background: '#e3f2fd',
                borderRadius: '6px',
                textAlign: 'center'
              }}
            >
              <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.25rem' }}>
                Confidence
              </div>
              <div style={{ fontSize: '1.25rem', fontWeight: '600', color: '#1976d2' }}>
                {Math.round(incident.confidence * 100)}%
              </div>
            </div>
            <div
