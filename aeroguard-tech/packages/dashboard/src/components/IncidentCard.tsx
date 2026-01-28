import React from 'react'

export interface Incident {
  incident_id: string
  title: string
  description?: string
  priority_score: number
  conflict_score: number
  confidence: number
  signals?: any[]
  [key: string]: any
}

interface IncidentCardProps {
  incident: Incident
  onClick: () => void
  isSelected?: boolean
}

export default function IncidentCard({ incident, onClick, isSelected }: IncidentCardProps) {
  const getPriorityColor = (score: number) => {
    if (score >= 0.7) return '#f44336' // High - red
    if (score >= 0.5) return '#ff9800' // Medium - orange
    return '#4caf50' // Low - green
  }

  const getPriorityLabel = (score: number) => {
    if (score >= 0.7) return 'HIGH'
    if (score >= 0.5) return 'MEDIUM'
    return 'LOW'
  }

  const priorityColor = getPriorityColor(incident.priority_score)
  const priorityLabel = getPriorityLabel(incident.priority_score)

  return (
    <div
      onClick={onClick}
      style={{
        background: isSelected ? '#e3f2fd' : 'white',
        border: isSelected ? '2px solid #2196f3' : '1px solid #ddd',
        borderRadius: '8px',
        padding: '1rem',
        marginBottom: '0.75rem',
        cursor: 'pointer',
        transition: 'all 0.2s',
        boxShadow: isSelected ? '0 2px 8px rgba(33, 150, 243, 0.3)' : '0 1px 3px rgba(0,0,0,0.1)'
      }}
      onMouseEnter={(e) => {
        if (!isSelected) {
          e.currentTarget.style.boxShadow = '0 2px 6px rgba(0,0,0,0.15)'
          e.currentTarget.style.transform = 'translateY(-2px)'
        }
      }}
      onMouseLeave={(e) => {
        if (!isSelected) {
          e.currentTarget.style.boxShadow = '0 1px 3px rgba(0,0,0,0.1)'
          e.currentTarget.style.transform = 'translateY(0)'
        }
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '0.5rem' }}>
        <div style={{ flex: 1 }}>
          <div style={{ 
            display: 'inline-block',
            background: priorityColor,
            color: 'white',
            padding: '0.25rem 0.5rem',
            borderRadius: '4px',
            fontSize: '0.75rem',
            fontWeight: '600',
            marginBottom: '0.5rem'
          }}>
            {priorityLabel}
          </div>
          <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '0.25rem' }}>
            {incident.incident_id}
          </div>
          <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1rem', fontWeight: '600', color: '#333' }}>
            {incident.title}
          </h3>
        </div>
      </div>

      {incident.description && (
        <p style={{ 
          fontSize: '0.85rem', 
          color: '#666', 
          margin: '0 0 0.75rem 0',
          lineHeight: '1.4',
          display: '-webkit-box',
          WebkitLineClamp: 2,
          WebkitBoxOrient: 'vertical',
          overflow: 'hidden'
        }}>
          {incident.description}
        </p>
      )}

      <div style={{ display: 'flex', gap: '1rem', fontSize: '0.8rem', color: '#888' }}>
        <div>
          <span style={{ fontWeight: '600' }}>Priority:</span> {Math.round(incident.priority_score * 100)}%
        </div>
        <div>
          <span style={{ fontWeight: '600' }}>Confidence:</span> {Math.round(incident.confidence * 100)}%
        </div>
        <div>
          <span style={{ fontWeight: '600' }}>Conflict:</span> {Math.round(incident.conflict_score * 100)}%
        </div>
        {incident.signals && (
          <div>
            <span style={{ fontWeight: '600' }}>Signals:</span> {incident.signals.length}
          </div>
        )}
      </div>
    </div>
  )
}

