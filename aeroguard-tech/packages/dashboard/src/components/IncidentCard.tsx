import React, { CSSProperties, MouseEvent } from 'react'

export interface Incident {
  incident_id: string
  title: string
  description?: string
  priority_score: number
  conflict_score: number
  confidence: number
  signals?: Signal[]
}

export interface Signal {
  [key: string]: unknown
}

interface IncidentCardProps {
  incident: Incident
  onClick: () => void
  isSelected?: boolean
}

const PRIORITY_THRESHOLDS = {
  HIGH: 0.7,
  MEDIUM: 0.5,
} as const

const PRIORITY_COLORS = {
  HIGH: '#f44336',
  MEDIUM: '#ff9800',
  LOW: '#4caf50',
} as const

const PRIORITY_LABELS = {
  HIGH: 'HIGH',
  MEDIUM: 'MEDIUM',
  LOW: 'LOW',
} as const

function getPriorityColor(score: number): string {
  if (score >= PRIORITY_THRESHOLDS.HIGH) return PRIORITY_COLORS.HIGH
  if (score >= PRIORITY_THRESHOLDS.MEDIUM) return PRIORITY_COLORS.MEDIUM
  return PRIORITY_COLORS.LOW
}

function getPriorityLabel(score: number): string {
  if (score >= PRIORITY_THRESHOLDS.HIGH) return PRIORITY_LABELS.HIGH
  if (score >= PRIORITY_THRESHOLDS.MEDIUM) return PRIORITY_LABELS.MEDIUM
  return PRIORITY_LABELS.LOW
}

function formatPercentage(value: number): string {
  return `${Math.round(value * 100)}%`
}

const styles = {
  container: (isSelected: boolean): CSSProperties => ({
    background: isSelected ? '#e3f2fd' : 'white',
    border: isSelected ? '2px solid #2196f3' : '1px solid #ddd',
    borderRadius: '8px',
    padding: '1rem',
    marginBottom: '0.75rem',
    cursor: 'pointer',
    transition: 'all 0.2s',
    boxShadow: isSelected
      ? '0 2px 8px rgba(33, 150, 243, 0.3)'
      : '0 1px 3px rgba(0,0,0,0.1)',
  }),
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: '0.5rem',
  } as CSSProperties,
  headerContent: {
    flex: 1,
  } as CSSProperties,
  priorityBadge: (color: string): CSSProperties => ({
    display: 'inline-block',
    background: color,
    color: 'white',
    padding: '0.25rem 0.5rem',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontWeight: '600',
    marginBottom: '0.5rem',
  }),
  incidentId: {
    fontSize: '0.85rem',
    color: '#666',
    marginBottom: '0.25rem',
  } as CSSProperties,
  title: {
    margin: '0 0 0.5rem 0',
    fontSize: '1rem',
    fontWeight: '600',
    color: '#333',
  } as CSSProperties,
  description: {
    fontSize: '0.85rem',
    color: '#666',
    margin: '0 0 0.75rem 0',
    lineHeight: '1.4',
    display: '-webkit-box',
    WebkitLineClamp: 2,
    WebkitBoxOrient: 'vertical',
    overflow: 'hidden',
  } as CSSProperties,
  metricsContainer: {
    display: 'flex',
    gap: '1rem',
    fontSize: '0.8rem',
    color: '#888',
  } as CSSProperties,
  metricLabel: {
    fontWeight: '600',
  } as CSSProperties,
}

export default function IncidentCard({
  incident,
  onClick,
  isSelected = false,
}: IncidentCardProps): React.ReactElement {
  const priorityColor = getPriorityColor(incident.priority_score)
  const priorityLabel = getPriorityLabel(incident.priority_score)

  const handleMouseEnter = (e: MouseEvent<HTMLDivElement>): void => {
    if (!isSelected) {
      const target = e.currentTarget
      target.style.boxShadow = '0 2px 6px rgba(0,0,0,0.15)'
      target.style.transform = 'translateY(-2px)'
    }
  }

  const handleMouseLeave = (e: MouseEvent<HTMLDivElement>): void => {
    if (!isSelected) {
      const target = e.currentTarget
      target.style.boxShadow = '0 1px 3px rgba(0,0,0,0.1)'
      target.style.transform = 'translateY(0)'
    }
  }

  return (
    <div
      onClick={onClick}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      style={styles.container(isSelected)}
      role="button"
      tabIndex={0}
      aria-pressed={isSelected}
    >
      <div style={styles.header}>
        <div style={styles.headerContent}>
          <div style={styles.priorityBadge(priorityColor)}>
            {priorityLabel}
          </div>
          <div style={styles.incidentId}>
            {incident.incident_id}
          </div>
          <h3 style={styles.title}>
            {incident.title}
          </h3>
        </div>
      </div>

      {incident.description && (
        <p style={styles.description}>
          {incident.description}
        </p>
      )}

      <div style={styles.metricsContainer}>
        <div>
          <span style={styles.metricLabel}>Priority:</span>{' '}
          {formatPercentage(incident.priority_score)}
        </div>
        <div>
          <span style={styles.metricLabel}>Confidence:</span>{' '}
          {formatPercentage(incident.confidence)}
        </div>
        <div>
          <span style={styles.metricLabel}>Conflict:</span>{' '}
          {formatPercentage(incident.conflict_score)}
        </div>
        {incident.signals && incident.signals.length > 0 && (
          <div>
            <span style={styles.metricLabel}>Signals:</span>{' '}
            {incident.signals.length}
          </div>
        )}
      </div>
    </div>
  )
}
**Key improvements:**

1. **Type Safety**: Replaced `any[]` with `Signal[]` interface; added explicit return types and parameter types
2. **Constants**: Extracted magic numbers and color values into named constants for maintainability
3. **Helper Functions**: Created `formatPercentage()` to reduce duplication
4. **Styles Object**: Centralized all styles with proper `CSSProperties` typing
5. **Event Handlers**: Extracted inline handlers with proper typing
6. **Accessibility**: Added `role="button"`, `tabIndex`, and `aria-pressed` attributes
7. **Null Safety**: Added length check before rendering signals count
8. **Code Organization**: Improved readability with better structure and removed inline style duplication
9. **Default Props**: Used default parameter for `isSelected`
