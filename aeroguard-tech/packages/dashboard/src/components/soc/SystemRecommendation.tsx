import React, { useState } from 'react'
import { DecisionBundle } from '../../types/soc'

interface SystemRecommendationProps {
  bundle: DecisionBundle
}

export default function SystemRecommendation({ bundle }: SystemRecommendationProps) {
  const [showMeta, setShowMeta] = useState(false)
  
  const { incidentAnalysis, recommendedAction, consensus, meta } = bundle
  
  // Action label mapping
  const actionLabels: Record<string, string> = {
    request_more_evidence: 'Request More Evidence',
    dispatch_responder: 'Dispatch Responder',
    freeze_donation_flow: 'Freeze Donation Flow',
    monitor_only: 'Monitor Only'
  }
  
  // Action colors
  const actionColors: Record<string, string> = {
    request_more_evidence: '#9E9E9E',
    dispatch_responder: '#2196F3',
    freeze_donation_flow: '#FF9800',
    monitor_only: '#4CAF50'
  }
  
  // Severity colors
  const severityColors: Record<string, string> = {
    low: '#4CAF50',
    medium: '#FF9800',
    high: '#F44336',
    critical: '#9C27B0'
  }
  
  const actionLabel = actionLabels[recommendedAction] || recommendedAction
  const actionColor = actionColors[recommendedAction] || '#666'
  const severityColor = severityColors[incidentAnalysis.severity] || '#666'
  const confidencePercent = Math.round(incidentAnalysis.confidence * 100)
  
  return (
    <div style={{
      padding: '1.5rem',
      background: 'white',
      borderRadius: '12px',
      border: '1px solid #e5e7eb',
      marginBottom: '1.5rem',
      boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)'
    }}>
      {/* Header */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'flex-start',
        marginBottom: '1rem'
      }}>
        <h3 style={{
          margin: 0,
          fontSize: '1.25rem',
          fontWeight: 600,
          color: '#1a1a1a'
        }}>
          🤖 System Recommendation
        </h3>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <span style={{
            padding: '0.25rem 0.75rem',
            borderRadius: '20px',
            background: actionColor,
            color: 'white',
            fontSize: '0.875rem',
            fontWeight: 600,
            textTransform: 'uppercase',
            letterSpacing: '0.5px'
          }}>
            {actionLabel}
          </span>
          <span style={{
            padding: '0.25rem 0.75rem',
            borderRadius: '20px',
            background: severityColor,
            color: 'white',
            fontSize: '0.875rem',
            fontWeight: 600,
            textTransform: 'uppercase'
          }}>
            {incidentAnalysis.severity}
          </span>
        </div>
      </div>
      
      {/* Explanation */}
      <div style={{ marginBottom: '1rem' }}>
        <div style={{
          fontSize: '0.875rem',
          color: '#666',
          marginBottom: '0.5rem',
          fontWeight: 500
        }}>
          Explanation
        </div>
        <div style={{
          padding: '0.75rem',
          background: '#f9fafb',
          borderRadius: '8px',
          fontSize: '0.9rem',
          lineHeight: '1.6',
          color: '#374151',
          borderLeft: '3px solid #667eea'
        }}>
          {incidentAnalysis.explanation}
        </div>
      </div>
      
      {/* Consensus Panel */}
      <div style={{
        marginBottom: '1rem',
        padding: '1rem',
        background: consensus.modelsAgree ? '#e8f5e9' : '#fff3e0',
        borderRadius: '8px',
        border: `1px solid ${consensus.modelsAgree ? '#4caf50' : '#ff9800'}`
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '0.75rem'
        }}>
          <div style={{
            fontSize: '0.875rem',
            fontWeight: 600,
            color: '#333'
          }}>
            Consensus Status
          </div>
          <div style={{
            padding: '0.25rem 0.75rem',
            borderRadius: '12px',
            background: consensus.modelsAgree ? '#4caf50' : '#ff9800',
            color: 'white',
            fontSize: '0.75rem',
            fontWeight: 600
          }}>
            {consensus.modelsAgree ? '✓ Models Agree' : '⚠ Models Disagree'}
          </div>
        </div>
        
        {/* Vote List */}
        <div style={{ marginTop: '0.75rem' }}>
          <div style={{
            fontSize: '0.8rem',
            color: '#666',
            marginBottom: '0.5rem',
            fontWeight: 500
          }}>
            Model Votes ({consensus.votes.length})
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {consensus.votes.map((vote, idx) => (
              <div
                key={idx}
                style={{
                  padding: '0.75rem',
                  background: 'white',
                  borderRadius: '6px',
                  border: '1px solid #e0e0e0',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}
              >
                <div style={{ flex: 1 }}>
                  <div style={{
                    fontSize: '0.85rem',
                    fontWeight: 600,
                    color: '#333',
                    marginBottom: '0.25rem'
                  }}>
                    {vote.model}
                  </div>
                  <div style={{
                    fontSize: '0.8rem',
                    color: '#666'
                  }}>
                    {actionLabels[vote.vote] || vote.vote}
                  </div>
                  {vote.reasoning && (
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#999',
                      marginTop: '0.25rem',
                      fontStyle: 'italic'
                    }}>
                      {vote.reasoning}
                    </div>
                  )}
                </div>
                <div style={{
                  padding: '0.25rem 0.75rem',
                  borderRadius: '12px',
                  background: vote.confidence >= 0.7 ? '#e8f5e9' : vote.confidence >= 0.4 ? '#fff3e0' : '#ffebee',
                  color: vote.confidence >= 0.7 ? '#2e7d32' : vote.confidence >= 0.4 ? '#e65100' : '#c62828',
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  minWidth: '60px',
                  textAlign: 'center'
                }}>
                  {Math.round(vote.confidence * 100)}%
                </div>
              </div>
            ))}
          </div>
        </div>
        
        {/* Overall Confidence */}
        <div style={{
          marginTop: '0.75rem',
          paddingTop: '0.75rem',
          borderTop: '1px solid rgba(0,0,0,0.1)'
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '0.5rem'
          }}>
            <span style={{ fontSize: '0.85rem', color: '#666', fontWeight: 500 }}>
              Overall Confidence
            </span>
            <span style={{
              fontSize: '0.9rem',
              fontWeight: 600,
              color: '#333'
            }}>
              {confidencePercent}%
            </span>
          </div>
          <div style={{
            height: '8px',
            background: '#e0e0e0',
            borderRadius: '4px',
            overflow: 'hidden'
          }}>
            <div style={{
              height: '100%',
              width: `${confidencePercent}%`,
              background: confidencePercent >= 70 ? '#4caf50' : confidencePercent >= 40 ? '#ff9800' : '#f44336',
              transition: 'width 0.3s ease',
              borderRadius: '4px'
            }} />
          </div>
        </div>
      </div>
      
      {/* Meta Information (Collapsible) */}
      <div style={{
        borderTop: '1px solid #e5e7eb',
        paddingTop: '1rem'
      }}>
        <button
          onClick={() => setShowMeta(!showMeta)}
          style={{
            background: 'none',
            border: 'none',
            padding: 0,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            color: '#666',
            fontSize: '0.85rem',
            fontWeight: 500
          }}
        >
          <span>{showMeta ? '▼' : '▶'}</span>
          <span>Model Information</span>
        </button>
        {showMeta && (
          <div style={{
            marginTop: '0.75rem',
            padding: '0.75rem',
            background: '#f9fafb',
            borderRadius: '6px',
            fontSize: '0.8rem',
            color: '#666'
          }}>
            <div style={{ marginBottom: '0.5rem' }}>
              <strong>Prompt Version:</strong> {meta.prompt_version}
            </div>
            <div style={{ marginBottom: '0.5rem' }}>
              <strong>Models Used:</strong> {meta.models_used.join(', ')}
            </div>
            <div>
              <strong>Latency:</strong> {meta.latency_ms}ms
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
