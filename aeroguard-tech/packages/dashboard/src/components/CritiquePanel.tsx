import React from 'react'

interface Risk {
  risk: string
  severity: string
  impact: string
}

interface AlternativeHypothesis {
  hypothesis: string
  plausibility: number
  reasoning: string
  supporting_signals?: string[]
}

interface MissingEvidence {
  evidence_type: string
  description: string
  impact: string
  impact_on_confidence?: string
  how_to_obtain?: string
  suggested_sources?: string[]
}

interface CritiquePanelProps {
  risks: Risk[]
  alternatives: AlternativeHypothesis[]
  missingEvidence: MissingEvidence[]
}

function CritiquePanel({ risks, alternatives, missingEvidence }: CritiquePanelProps) {
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return '#d32f2f'
      case 'high': return '#f57c00'
      case 'medium': return '#fbc02d'
      case 'low': return '#388e3c'
      default: return '#666'
    }
  }

  const getImpactColor = (impact: string) => {
    switch (impact) {
      case 'high': return '#f57c00'
      case 'medium': return '#fbc02d'
      case 'low': return '#388e3c'
      default: return '#666'
    }
  }

  return (
    <div className="critique-panel">
      {risks && risks.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3 style={{ color: '#d32f2f', marginBottom: '1rem' }}>⚠️ Risks If Wrong</h3>
          {risks.map((risk, idx) => (
            <div 
              key={idx} 
              style={{ 
                marginBottom: '1rem', 
                padding: '1rem', 
                background: '#fff', 
                borderRadius: '6px',
                borderLeft: `4px solid ${getSeverityColor(risk.severity)}`
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '0.5rem' }}>
                <strong style={{ flex: 1 }}>{risk.risk}</strong>
                <span style={{ 
                  padding: '0.25rem 0.5rem', 
                  borderRadius: '4px', 
                  background: getSeverityColor(risk.severity),
                  color: 'white',
                  fontSize: '0.85rem',
                  fontWeight: '600'
                }}>
                  {risk.severity.toUpperCase()}
                </span>
              </div>
              <p style={{ margin: 0, color: '#555', fontSize: '0.9rem' }}>
                <strong>Impact:</strong> {risk.impact}
              </p>
            </div>
          ))}
        </div>
      )}

      {alternatives && alternatives.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3 style={{ color: '#1976d2', marginBottom: '1rem' }}>🔄 Alternative Hypotheses</h3>
          {alternatives.map((alt, idx) => (
            <div 
              key={idx} 
              style={{ 
                marginBottom: '1rem', 
                padding: '1rem', 
                background: '#fff', 
                borderRadius: '6px',
                borderLeft: '4px solid #1976d2'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '0.5rem' }}>
                <strong style={{ flex: 1 }}>{alt.hypothesis}</strong>
                <span style={{ 
                  padding: '0.25rem 0.5rem', 
                  borderRadius: '4px', 
                  background: '#e3f2fd',
                  color: '#1976d2',
                  fontSize: '0.85rem',
                  fontWeight: '600'
                }}>
                  {(alt.plausibility * 100).toFixed(0)}% plausible
                </span>
              </div>
              <p style={{ margin: '0.5rem 0', color: '#555', fontSize: '0.9rem' }}>
                {alt.reasoning}
              </p>
              {alt.supporting_signals && alt.supporting_signals.length > 0 && (
                <p style={{ margin: 0, fontSize: '0.85rem', color: '#777' }}>
                  <strong>Supporting signals:</strong> {alt.supporting_signals.join(', ')}
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      {missingEvidence && missingEvidence.length > 0 && (
        <div>
          <h3 style={{ color: '#7b1fa2', marginBottom: '1rem' }}>🔍 Evidence to Reduce Uncertainty</h3>
          {missingEvidence.map((evidence, idx) => (
            <div 
              key={idx} 
              style={{ 
                marginBottom: '1rem', 
                padding: '1rem', 
                background: '#fff', 
                borderRadius: '6px',
                borderLeft: `4px solid ${getImpactColor(evidence.impact || evidence.impact_on_confidence || 'medium')}`
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '0.5rem' }}>
                <strong style={{ flex: 1 }}>{evidence.description}</strong>
                <span style={{ 
                  padding: '0.25rem 0.5rem', 
                  borderRadius: '4px', 
                  background: getImpactColor(evidence.impact || evidence.impact_on_confidence || 'medium'),
                  color: 'white',
                  fontSize: '0.85rem',
                  fontWeight: '600',
                  marginLeft: '0.5rem'
                }}>
                  {evidence.impact || evidence.impact_on_confidence || 'medium'} impact
                </span>
              </div>
              <p style={{ margin: '0.25rem 0', fontSize: '0.85rem', color: '#666' }}>
                <strong>Type:</strong> {evidence.evidence_type}
              </p>
              {evidence.how_to_obtain && (
                <p style={{ margin: '0.25rem 0', fontSize: '0.9rem', color: '#555' }}>
                  <strong>How to obtain:</strong> {evidence.how_to_obtain}
                </p>
              )}
              {evidence.suggested_sources && evidence.suggested_sources.length > 0 && (
                <p style={{ margin: '0.25rem 0', fontSize: '0.85rem', color: '#777' }}>
                  <strong>Sources:</strong> {evidence.suggested_sources.join(', ')}
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      {(!risks || risks.length === 0) && 
       (!alternatives || alternatives.length === 0) && 
       (!missingEvidence || missingEvidence.length === 0) && (
        <p style={{ color: '#666', fontStyle: 'italic' }}>
          No critique analysis available
        </p>
      )}
    </div>
  )
}

export default CritiquePanel

