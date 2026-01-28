import React, { useState } from 'react'
import axios from 'axios'
import AnalystActions from './AnalystActions'

export interface Incident {
  incident_id: string
  title: string
  description?: string
  priority_score: number
  conflict_score: number
  confidence: number
  signals?: any[]
  missing_evidence?: any[]
  hypotheses?: any[]
  key_signals?: any[]
  [key: string]: any
}

interface IncidentDetailDrawerProps {
  incident: Incident | null
  onClose: () => void
  onTriageComplete?: (result: any) => void
}

export default function IncidentDetailDrawer({ incident, onClose, onTriageComplete }: IncidentDetailDrawerProps) {
  const [triageResult, setTriageResult] = useState<any>(null)
  const [loadingTriage, setLoadingTriage] = useState(false)
  const [similarIncidents, setSimilarIncidents] = useState<any[]>([])
  const [loadingSimilar, setLoadingSimilar] = useState(false)

  if (!incident) return null

  const handleRunTriage = async () => {
    if (!incident.signals || incident.signals.length === 0) {
      alert('No signals available for triage')
      return
    }

    setLoadingTriage(true)
    try {
      const response = await axios.post('/api/v1/triage/triage/request', {
        request_id: `triage_${incident.incident_id}`,
        signals: incident.signals,
        context: {
          timeframe: 'realtime',
          domain: 'security',
          priority: incident.priority_score >= 0.7 ? 'high' : 'medium'
        }
      })
      setTriageResult(response.data)
      if (onTriageComplete) {
        onTriageComplete(response.data)
      }
    } catch (error: any) {
      console.error('Triage error:', error)
      alert(`Triage failed: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoadingTriage(false)
    }
  }

  const handleFindSimilar = async () => {
    setLoadingSimilar(true)
    try {
      const response = await axios.get(`/api/v1/incidents/${incident.incident_id}/similar?k=5`)
      setSimilarIncidents(response.data.similar_incidents || [])
    } catch (error: any) {
      console.error('Similar incidents error:', error)
      alert(`Failed to find similar incidents: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoadingSimilar(false)
    }
  }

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
      >
      </div>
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
      <div style={{
        padding: '1rem',
        borderBottom: '1px solid #ddd',
        background: '#f5f5f5',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <h2 style={{ margin: 0, fontSize: '1.25rem', fontWeight: '600' }}>Incident Details</h2>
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
        >
          ×
        </button>
      </div>

      {/* Content */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: '1rem'
      }}>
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
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '0.75rem',
          marginBottom: '1.5rem'
        }}>
          <div style={{
            padding: '0.75rem',
            background: '#fff3e0',
            borderRadius: '6px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.25rem' }}>Priority</div>
            <div style={{ fontSize: '1.25rem', fontWeight: '600', color: '#f57c00' }}>
              {Math.round(incident.priority_score * 100)}%
            </div>
          </div>
          <div style={{
            padding: '0.75rem',
            background: '#e3f2fd',
            borderRadius: '6px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.25rem' }}>Confidence</div>
            <div style={{ fontSize: '1.25rem', fontWeight: '600', color: '#1976d2' }}>
              {Math.round(incident.confidence * 100)}%
            </div>
          </div>
          <div style={{
            padding: '0.75rem',
            background: '#fce4ec',
            borderRadius: '6px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.25rem' }}>Conflict</div>
            <div style={{ fontSize: '1.25rem', fontWeight: '600', color: '#c2185b' }}>
              {Math.round(incident.conflict_score * 100)}%
            </div>
          </div>
        </div>

        {/* Actions */}
        <div style={{ marginBottom: '1.5rem' }}>
          <button
            onClick={handleRunTriage}
            disabled={loadingTriage || !incident.signals || incident.signals.length === 0}
            style={{
              width: '100%',
              padding: '0.75rem',
              background: '#667eea',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '0.9rem',
              fontWeight: '600',
              cursor: loadingTriage ? 'not-allowed' : 'pointer',
              marginBottom: '0.5rem',
              opacity: loadingTriage ? 0.6 : 1
            }}
          >
            {loadingTriage ? 'Running Triage...' : 'Run Triage Analysis'}
          </button>
          <button
            onClick={handleFindSimilar}
            disabled={loadingSimilar}
            style={{
              width: '100%',
              padding: '0.75rem',
              background: '#4caf50',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '0.9rem',
              fontWeight: '600',
              cursor: loadingSimilar ? 'not-allowed' : 'pointer',
              opacity: loadingSimilar ? 0.6 : 1
            }}
          >
            {loadingSimilar ? 'Finding...' : 'Find Similar Incidents'}
          </button>
        </div>

        {/* Triage Result */}
        {triageResult && (
          <div style={{
            marginBottom: '1.5rem',
            padding: '1rem',
            background: '#f5f5f5',
            borderRadius: '6px'
          }}>
            <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '0.95rem', fontWeight: '600' }}>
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
                <ul style={{ margin: '0.5rem 0 0 1.5rem', padding: 0, fontSize: '0.85rem' }}>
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
            <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '0.95rem', fontWeight: '600' }}>
              Similar Incidents ({similarIncidents.length})
            </h4>
            {similarIncidents.map((similar, idx) => (
              <div key={idx} style={{
                padding: '0.75rem',
                background: 'white',
                borderRadius: '4px',
                marginBottom: '0.5rem',
                fontSize: '0.85rem'
              }}>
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

        {/* Signals */}
        {incident.signals && incident.signals.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '0.95rem', fontWeight: '600' }}>
              Signals ({incident.signals.length})
            </h4>
            <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
              {incident.signals.map((signal, idx) => (
                <div key={idx} style={{
                  padding: '0.75rem',
                  background: '#f9f9f9',
                  borderRadius: '4px',
                  marginBottom: '0.5rem',
                  fontSize: '0.85rem'
                }}>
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
        {incident.missing_evidence && incident.missing_evidence.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '0.95rem', fontWeight: '600' }}>
              Missing Evidence
            </h4>
            {incident.missing_evidence.map((evidence: any, idx: number) => (
              <div key={idx} style={{
                padding: '0.75rem',
                background: '#fff3e0',
                borderRadius: '4px',
                marginBottom: '0.5rem',
                fontSize: '0.85rem'
              }}>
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
            incidentId={incident.incident_id}
            decisionId={incident.incident_id}
            walletAddress="DemoAnalyst1111111111111111111111111"
            onActionComplete={(action, result) => {
              console.log('Action completed:', action, result)
            }}
          />
        </div>
      </div>
      </div>
    </>
  )
}

