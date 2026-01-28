import React, { useState, useMemo } from 'react'
import { Incident, IncidentStatus } from '../../types/soc'
import { normalizeIncident } from '../../utils/incidentNormalizer'

interface IncidentFeedProps {
  incidents: Incident[]
  selectedIncidentId?: string | null
  onSelectIncident: (incident: Incident) => void
  loading?: boolean
}

type SeverityFilter = 'all' | 'critical' | 'high' | 'medium' | 'low'
type StatusFilter = 'all' | IncidentStatus

export default function IncidentFeed({
  incidents,
  selectedIncidentId,
  onSelectIncident,
  loading
}: IncidentFeedProps) {
  const [severityFilter, setSeverityFilter] = useState<SeverityFilter>('all')
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all')
  const [searchQuery, setSearchQuery] = useState('')

  // Normalize incidents
  const normalizedIncidents = useMemo(
    () => incidents.map(normalizeIncident),
    [incidents]
  )

  // Filter incidents
  const filteredIncidents = useMemo(() => {
    return normalizedIncidents.filter((incident) => {
      // Severity filter
      if (severityFilter !== 'all' && incident.severity !== severityFilter) {
        return false
      }

      // Status filter
      if (statusFilter !== 'all' && incident.status !== statusFilter) {
        return false
      }

      // Search filter (title and explanation)
      if (searchQuery.trim()) {
        const query = searchQuery.toLowerCase()
        const titleMatch = incident.title.toLowerCase().includes(query)
        const explanationMatch = incident.explanation?.toLowerCase().includes(query) || false
        if (!titleMatch && !explanationMatch) {
          return false
        }
      }

      return true
    })
  }, [normalizedIncidents, severityFilter, statusFilter, searchQuery])

  // Sort by priorityScore descending
  const sortedIncidents = useMemo(() => {
    return [...filteredIncidents].sort(
      (a, b) => (b.priorityScore || 0) - (a.priorityScore || 0)
    )
  }, [filteredIncidents])

  const getPriorityAccentColor = (score: number) => {
    if (score >= 80) return '#f44336' // Red
    if (score >= 50) return '#ff9800' // Amber
    return '#4caf50' // Green/Neutral
  }

  const getSeverityBadgeColor = (severity: string) => {
    switch (severity) {
      case 'critical': return '#d32f2f'
      case 'high': return '#f44336'
      case 'medium': return '#ff9800'
      case 'low': return '#4caf50'
      default: return '#9e9e9e'
    }
  }

  const formatTime = (timestamp: string) => {
    try {
      const date = new Date(timestamp)
      const now = new Date()
      const diffMs = now.getTime() - date.getTime()
      const diffMins = Math.floor(diffMs / 60000)
      const diffHours = Math.floor(diffMs / 3600000)
      const diffDays = Math.floor(diffMs / 86400000)

      if (diffMins < 1) return 'Just now'
      if (diffMins < 60) return `${diffMins}m ago`
      if (diffHours < 24) return `${diffHours}h ago`
      if (diffDays < 7) return `${diffDays}d ago`
      return date.toLocaleDateString()
    } catch {
      return 'Unknown'
    }
  }

  return (
    <div style={{
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      background: 'white',
      borderRight: '1px solid #e0e0e0'
    }}>
      {/* Header */}
      <div style={{
        padding: 'var(--spacing-lg) var(--spacing-xl)',
        borderBottom: '1px solid #e5e7eb',
        background: '#ffffff',
        boxShadow: 'var(--shadow-sm)'
      }}>
        <h2 style={{
          margin: 0,
          fontSize: 'var(--font-size-xl)',
          fontWeight: '600',
          color: '#1a1a1a',
          marginBottom: 'var(--spacing-sm)',
          letterSpacing: '-0.01em'
        }}>
          📋 Incident Feed
        </h2>
        <div style={{
          fontSize: 'var(--font-size-sm)',
          color: '#6b7280',
          fontWeight: '500'
        }}>
          {loading ? '⏳ Loading...' : `${sortedIncidents.length} of ${normalizedIncidents.length} incidents`}
        </div>
      </div>

      {/* Filter Row */}
      <div style={{
        padding: 'var(--spacing-md) var(--spacing-lg)',
        borderBottom: '1px solid #e5e7eb',
        background: '#f9fafb',
        display: 'flex',
        flexDirection: 'column',
        gap: 'var(--spacing-sm)'
      }}>
        {/* Search Box */}
        <input
          type="text"
          placeholder="🔍 Search incidents..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          aria-label="Search incidents"
          style={{
            width: '100%',
            padding: 'var(--spacing-sm) var(--spacing-md)',
            border: '1px solid #d1d5db',
            borderRadius: 'var(--border-radius-md)',
            fontSize: 'var(--font-size-sm)',
            outline: 'none',
            transition: 'all 0.2s ease',
            background: 'white',
            boxShadow: 'var(--shadow-sm)'
          }}
          onFocus={(e) => {
            e.target.style.borderColor = '#667eea'
            e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)'
          }}
          onBlur={(e) => {
            e.target.style.borderColor = '#d1d5db'
            e.target.style.boxShadow = 'var(--shadow-sm)'
          }}
        />

        {/* Filter Dropdowns */}
        <div style={{
          display: 'flex',
          gap: 'var(--spacing-sm)'
        }}>
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value as SeverityFilter)}
            aria-label="Filter by severity"
            style={{
              flex: 1,
              padding: 'var(--spacing-sm) var(--spacing-md)',
              border: '1px solid #d1d5db',
              borderRadius: 'var(--border-radius-md)',
              fontSize: 'var(--font-size-sm)',
              background: 'white',
              cursor: 'pointer',
              outline: 'none',
              transition: 'all 0.2s ease',
              boxShadow: 'var(--shadow-sm)',
              fontWeight: '500'
            }}
            onFocus={(e) => {
              e.target.style.borderColor = '#667eea'
              e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)'
            }}
            onBlur={(e) => {
              e.target.style.borderColor = '#d1d5db'
              e.target.style.boxShadow = 'var(--shadow-sm)'
            }}
          >
            <option value="all">All Severities</option>
            <option value="critical">🔴 Critical</option>
            <option value="high">🟠 High</option>
            <option value="medium">🟡 Medium</option>
            <option value="low">🟢 Low</option>
          </select>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as StatusFilter)}
            aria-label="Filter by status"
            style={{
              flex: 1,
              padding: 'var(--spacing-sm) var(--spacing-md)',
              border: '1px solid #d1d5db',
              borderRadius: 'var(--border-radius-md)',
              fontSize: 'var(--font-size-sm)',
              background: 'white',
              cursor: 'pointer',
              outline: 'none',
              transition: 'all 0.2s ease',
              boxShadow: 'var(--shadow-sm)',
              fontWeight: '500'
            }}
            onFocus={(e) => {
              e.target.style.borderColor = '#667eea'
              e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)'
            }}
            onBlur={(e) => {
              e.target.style.borderColor = '#d1d5db'
              e.target.style.boxShadow = 'var(--shadow-sm)'
            }}
          >
            <option value="all">All Status</option>
            <option value="new">🆕 New</option>
            <option value="triaging">🔍 Triaging</option>
            <option value="dispatched">🚨 Dispatched</option>
            <option value="flagged">🚩 Flagged</option>
            <option value="resolved">✅ Resolved</option>
          </select>
        </div>
      </div>

      {/* Feed Content */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: 'var(--spacing-lg)',
        background: '#f9fafb'
      }}>
        {loading && sortedIncidents.length === 0 ? (
          <div style={{
            padding: '2rem',
            textAlign: 'center',
            color: '#999'
          }}>
            Loading incidents...
          </div>
        ) : sortedIncidents.length === 0 ? (
          <div style={{
            padding: '2rem',
            textAlign: 'center',
            color: '#999'
          }}>
            No incidents found
          </div>
        ) : (
          sortedIncidents.map((incident) => {
            const accentColor = getPriorityAccentColor(incident.priorityScore)
            const severityBadgeColor = getSeverityBadgeColor(incident.severity)
            const isSelected = selectedIncidentId === incident.id || selectedIncidentId === incident.incident_id
            const confidencePercent = Math.round(incident.confidence * 100)

            return (
              <div
                key={incident.id}
                onClick={() => onSelectIncident(incident)}
                style={{
                  background: isSelected ? '#eff6ff' : 'white',
                  border: isSelected 
                    ? `2px solid ${accentColor}` 
                    : `1px solid #e5e7eb`,
                  borderLeft: `4px solid ${accentColor}`,
                  borderRadius: 'var(--border-radius-lg)',
                  padding: 'var(--spacing-lg)',
                  marginBottom: 'var(--spacing-md)',
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                  boxShadow: isSelected
                    ? `0 4px 12px ${accentColor}30, var(--shadow-md)`
                    : 'var(--shadow-sm)'
                }}
                role="button"
                tabIndex={0}
                aria-label={`Select incident: ${incident.title}`}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault()
                    onSelectIncident(incident)
                  }
                }}
                onMouseEnter={(e) => {
                  if (!isSelected) {
                    e.currentTarget.style.boxShadow = `0 4px 12px ${accentColor}30, var(--shadow-md)`
                    e.currentTarget.style.transform = 'translateY(-2px)'
                    e.currentTarget.style.borderColor = accentColor
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isSelected) {
                    e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
                    e.currentTarget.style.transform = 'translateY(0)'
                    e.currentTarget.style.borderColor = '#e5e7eb'
                  }
                }}
              >
                {/* Header: Severity Badge & Time */}
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '0.75rem'
                }}>
                  <span style={{
                    padding: '0.25rem 0.6rem',
                    borderRadius: '12px',
                    fontSize: '0.7rem',
                    fontWeight: '600',
                    background: severityBadgeColor,
                    color: 'white',
                    textTransform: 'uppercase',
                    letterSpacing: '0.5px'
                  }}>
                    {incident.severity}
                  </span>
                  <span style={{
                    fontSize: 'var(--font-size-xs)',
                    color: '#6b7280',
                    fontWeight: '500'
                  }}>
                    🕐 {formatTime(incident.createdAt)}
                  </span>
                </div>

                {/* Title */}
                <h3 style={{
                  margin: '0 0 var(--spacing-sm) 0',
                  fontSize: 'var(--font-size-base)',
                  fontWeight: '600',
                  color: '#1a1a1a',
                  lineHeight: '1.4',
                  letterSpacing: '-0.01em'
                }}>
                  {incident.title}
                </h3>

                {/* Priority Score - Big */}
                <div style={{
                  display: 'flex',
                  alignItems: 'baseline',
                  gap: '0.5rem',
                  marginBottom: '0.75rem'
                }}>
                  <span style={{
                    fontSize: '2rem',
                    fontWeight: '700',
                    color: accentColor,
                    lineHeight: 1
                  }}>
                    {incident.priorityScore}
                  </span>
                  <span style={{
                    fontSize: '1rem',
                    color: '#999',
                    fontWeight: '500'
                  }}>
                    / 100
                  </span>
                </div>

                {/* Confidence Bar */}
                <div style={{
                  marginBottom: '0.75rem'
                }}>
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    marginBottom: '0.25rem'
                  }}>
                    <span style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      fontWeight: '500'
                    }}>
                      Confidence
                    </span>
                    <span style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      fontWeight: '600'
                    }}>
                      {confidencePercent}%
                    </span>
                  </div>
                  <div style={{
                    width: '100%',
                    height: '6px',
                    background: '#e0e0e0',
                    borderRadius: '3px',
                    overflow: 'hidden'
                  }}>
                    <div style={{
                      width: `${confidencePercent}%`,
                      height: '100%',
                      background: confidencePercent >= 70 
                        ? '#4caf50' 
                        : confidencePercent >= 40 
                        ? '#ff9800' 
                        : '#f44336',
                      borderRadius: '3px',
                      transition: 'width 0.3s ease'
                    }} />
                  </div>
                </div>

                {/* Explanation - 1 line clamp */}
                {incident.explanation && (
                  <p style={{
                    fontSize: '0.85rem',
                    color: '#666',
                    margin: '0 0 0.5rem 0',
                    lineHeight: '1.4',
                    display: '-webkit-box',
                    WebkitLineClamp: 1,
                    WebkitBoxOrient: 'vertical',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis'
                  }}>
                    {incident.explanation}
                  </p>
                )}

                {/* Footer: ID & Status */}
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  fontSize: '0.75rem',
                  color: '#999',
                  paddingTop: '0.5rem',
                  borderTop: '1px solid #f0f0f0'
                }}>
                  <span style={{
                    fontFamily: 'monospace',
                    fontSize: '0.7rem'
                  }}>
                    {incident.id}
                  </span>
                  <span style={{
                    padding: '0.2rem 0.5rem',
                    borderRadius: '4px',
                    background: incident.status === 'resolved' ? '#e8f5e9' :
                                incident.status === 'flagged' ? '#ffebee' :
                                incident.status === 'dispatched' ? '#e3f2fd' :
                                incident.status === 'triaging' ? '#fff3e0' : '#f5f5f5',
                    color: incident.status === 'resolved' ? '#2e7d32' :
                           incident.status === 'flagged' ? '#c62828' :
                           incident.status === 'dispatched' ? '#1565c0' :
                           incident.status === 'triaging' ? '#e65100' : '#666',
                    textTransform: 'capitalize',
                    fontWeight: '500'
                  }}>
                    {incident.status}
                  </span>
                </div>
              </div>
            )
          })
        )}
      </div>
    </div>
  )
}

