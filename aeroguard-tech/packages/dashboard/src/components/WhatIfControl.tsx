import React, { useState, useEffect, useMemo } from 'react'

interface Incident {
  id: string
  title?: string
  incident_id?: string
  priority_score?: number
  confidence?: number
  conflict_score?: number
  impact?: number
  urgency?: number
  [key: string]: any
}

interface WhatIfControlProps {
  incidents: Incident[]
  onRankingChange?: (rankedIncidents: RankedIncident[]) => void
}

interface RankedIncident extends Incident {
  originalRank: number
  newRank: number
  rankChange: number
  explanation: string
}

function WhatIfControl({ incidents, onRankingChange }: WhatIfControlProps) {
  const [impactWeight, setImpactWeight] = useState(0.3)
  const [urgencyWeight, setUrgencyWeight] = useState(0.3)
  const [confidenceWeight, setConfidenceWeight] = useState(0.3)
  const [conflictPenalty, setConflictPenalty] = useState(0.1)

  // Calculate ranked incidents based on weights
  const rankedIncidents = useMemo(() => {
    if (!incidents || incidents.length === 0) return []

    // Calculate scores for each incident
    const scored = incidents.map((incident, originalIndex) => {
      const impact = incident.impact ?? incident.priority_score ?? 0.5
      const urgency = incident.urgency ?? incident.priority_score ?? 0.5
      const confidence = incident.confidence ?? 0.7
      const conflict = incident.conflict_score ?? 0.0

      // Calculate weighted score
      const baseScore = 
        (impact * impactWeight) +
        (urgency * urgencyWeight) +
        (confidence * confidenceWeight)
      
      // Apply conflict penalty
      const finalScore = baseScore - (conflict * conflictPenalty)

      return {
        ...incident,
        originalRank: originalIndex + 1,
        calculatedScore: finalScore,
        impact,
        urgency,
        confidence,
        conflict
      }
    })

    // Sort by calculated score (descending)
    const sorted = [...scored].sort((a, b) => b.calculatedScore - a.calculatedScore)

    // Assign new ranks and generate explanations
    return sorted.map((incident, newIndex) => {
      const newRank = newIndex + 1
      const rankChange = incident.originalRank - newRank
      
      // Generate explanation for rank change
      let explanation = ''
      if (rankChange > 0) {
        // Moved up
        const reasons: string[] = []
        if (conflictPenalty > 0.05 && incident.conflict < 0.3) {
          reasons.push('low conflict score')
        }
        if (confidenceWeight > 0.2 && incident.confidence > 0.7) {
          reasons.push('high confidence')
        }
        if (impactWeight > 0.2 && incident.impact > 0.6) {
          reasons.push('high impact')
        }
        if (urgencyWeight > 0.2 && incident.urgency > 0.6) {
          reasons.push('high urgency')
        }
        
        if (reasons.length > 0) {
          explanation = `Rank improved by ${rankChange} because ${reasons.join(' and ')}`
        } else {
          explanation = `Rank improved by ${rankChange} due to weighted scoring`
        }
      } else if (rankChange < 0) {
        // Moved down
        const reasons: string[] = []
        if (conflictPenalty > 0.05 && incident.conflict > 0.5) {
          reasons.push('high conflict penalty')
        }
        if (confidenceWeight > 0.2 && incident.confidence < 0.5) {
          reasons.push('low confidence')
        }
        if (impactWeight > 0.2 && incident.impact < 0.4) {
          reasons.push('low impact')
        }
        if (urgencyWeight > 0.2 && incident.urgency < 0.4) {
          reasons.push('low urgency')
        }
        
        if (reasons.length > 0) {
          explanation = `Rank decreased by ${Math.abs(rankChange)} because ${reasons.join(' and ')}`
        } else {
          explanation = `Rank decreased by ${Math.abs(rankChange)} due to weighted scoring`
        }
      } else {
        explanation = 'Rank unchanged'
      }

      return {
        ...incident,
        newRank,
        rankChange,
        explanation
      } as RankedIncident
    })
  }, [incidents, impactWeight, urgencyWeight, confidenceWeight, conflictPenalty])

  useEffect(() => {
    if (onRankingChange) {
      onRankingChange(rankedIncidents)
    }
  }, [rankedIncidents, onRankingChange])

  const handleWeightChange = (type: string, value: number) => {
    switch (type) {
      case 'impact':
        setImpactWeight(value)
        break
      case 'urgency':
        setUrgencyWeight(value)
        break
      case 'confidence':
        setConfidenceWeight(value)
        break
      case 'conflict':
        setConflictPenalty(value)
        break
    }
  }

  const totalWeight = impactWeight + urgencyWeight + confidenceWeight
  const weightWarning = totalWeight > 1.0 || totalWeight < 0.5

  return (
    <div style={{ padding: '1rem' }}>
      {/* Weight Controls */}
      <div style={{
        background: '#fff',
        padding: '1.5rem',
        borderRadius: '8px',
        marginBottom: '2rem',
        border: weightWarning ? '2px solid #f44336' : '2px solid #667eea'
      }}>
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>
          ⚖️ What-If Weight Controls
        </h3>

        {weightWarning && (
          <div style={{
            padding: '0.75rem',
            background: '#ffebee',
            borderRadius: '6px',
            marginBottom: '1rem',
            color: '#c62828',
            fontSize: '0.85rem'
          }}>
            ⚠️ Total weight: {(totalWeight * 100).toFixed(0)}% (recommended: 50-100%)
          </div>
        )}

        {/* Impact Weight */}
        <div style={{ marginBottom: '1.5rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            marginBottom: '0.5rem',
            fontSize: '0.9rem'
          }}>
            <span style={{ fontWeight: '600' }}>Impact Weight</span>
            <span style={{ color: '#667eea', fontWeight: 'bold' }}>
              {(impactWeight * 100).toFixed(0)}%
            </span>
          </div>
          <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={impactWeight}
            onChange={(e) => handleWeightChange('impact', parseFloat(e.target.value))}
            style={{
              width: '100%',
              height: '8px',
              borderRadius: '4px',
              background: `linear-gradient(to right, #e0e0e0 0%, #4CAF50 ${impactWeight * 100}%, #e0e0e0 ${impactWeight * 100}%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
        </div>

        {/* Urgency Weight */}
        <div style={{ marginBottom: '1.5rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            marginBottom: '0.5rem',
            fontSize: '0.9rem'
          }}>
            <span style={{ fontWeight: '600' }}>Urgency Weight</span>
            <span style={{ color: '#FF9800', fontWeight: 'bold' }}>
              {(urgencyWeight * 100).toFixed(0)}%
            </span>
          </div>
          <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={urgencyWeight}
            onChange={(e) => handleWeightChange('urgency', parseFloat(e.target.value))}
            style={{
              width: '100%',
              height: '8px',
              borderRadius: '4px',
              background: `linear-gradient(to right, #e0e0e0 0%, #FF9800 ${urgencyWeight * 100}%, #e0e0e0 ${urgencyWeight * 100}%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
        </div>

        {/* Confidence Weight */}
        <div style={{ marginBottom: '1.5rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            marginBottom: '0.5rem',
            fontSize: '0.9rem'
          }}>
            <span style={{ fontWeight: '600' }}>Confidence Weight</span>
            <span style={{ color: '#2196F3', fontWeight: 'bold' }}>
              {(confidenceWeight * 100).toFixed(0)}%
            </span>
          </div>
          <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={confidenceWeight}
            onChange={(e) => handleWeightChange('confidence', parseFloat(e.target.value))}
            style={{
              width: '100%',
              height: '8px',
              borderRadius: '4px',
              background: `linear-gradient(to right, #e0e0e0 0%, #2196F3 ${confidenceWeight * 100}%, #e0e0e0 ${confidenceWeight * 100}%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
        </div>

        {/* Conflict Penalty */}
        <div style={{ marginBottom: '1rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            marginBottom: '0.5rem',
            fontSize: '0.9rem'
          }}>
            <span style={{ fontWeight: '600' }}>Conflict Penalty</span>
            <span style={{ color: '#f44336', fontWeight: 'bold' }}>
              {(conflictPenalty * 100).toFixed(0)}%
            </span>
          </div>
          <input
            type="range"
            min="0"
            max="0.5"
            step="0.01"
            value={conflictPenalty}
            onChange={(e) => handleWeightChange('conflict', parseFloat(e.target.value))}
            style={{
              width: '100%',
              height: '8px',
              borderRadius: '4px',
              background: `linear-gradient(to right, #e0e0e0 0%, #f44336 ${(conflictPenalty / 0.5) * 100}%, #e0e0e0 ${(conflictPenalty / 0.5) * 100}%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
          <div style={{ fontSize: '0.75rem', color: '#999', marginTop: '0.25rem' }}>
            Higher penalty reduces rank for incidents with high conflict scores
          </div>
        </div>
      </div>

      {/* Ranked Incident List */}
      <div style={{
        background: '#fff',
        padding: '1.5rem',
        borderRadius: '8px'
      }}>
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>
          📊 Ranked Incidents (Live)
        </h3>

        {rankedIncidents.length === 0 ? (
          <div style={{ padding: '2rem', textAlign: 'center', color: '#999' }}>
            No incidents to rank
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {rankedIncidents.map((incident, idx) => {
              const hasChanged = incident.rankChange !== 0
              
              return (
                <div
                  key={incident.id || incident.incident_id || idx}
                  style={{
                    padding: '1rem',
                    background: hasChanged 
                      ? (incident.rankChange > 0 ? '#e8f5e9' : '#ffebee')
                      : '#f9f9f9',
                    borderRadius: '8px',
                    border: hasChanged
                      ? `2px solid ${incident.rankChange > 0 ? '#4CAF50' : '#f44336'}`
                      : '1px solid #ddd',
                    transition: 'all 0.3s'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    {/* Rank */}
                    <div style={{
                      minWidth: '60px',
                      textAlign: 'center'
                    }}>
                      <div style={{
                        fontSize: '1.5rem',
                        fontWeight: 'bold',
                        color: hasChanged 
                          ? (incident.rankChange > 0 ? '#4CAF50' : '#f44336')
                          : '#666'
                      }}>
                        #{incident.newRank}
                      </div>
                      {hasChanged && (
                        <div style={{
                          fontSize: '0.75rem',
                          color: '#999',
                          marginTop: '0.25rem'
                        }}>
                          Was #{incident.originalRank}
                        </div>
                      )}
                    </div>

                    {/* Rank Change Arrow */}
                    {hasChanged && (
                      <div style={{
                        fontSize: '1.5rem',
                        color: incident.rankChange > 0 ? '#4CAF50' : '#f44336'
                      }}>
                        {incident.rankChange > 0 ? '↑' : '↓'}
                      </div>
                    )}

                    {/* Incident Info */}
                    <div style={{ flex: 1 }}>
                      <div style={{ 
                        fontWeight: 'bold', 
                        marginBottom: '0.5rem',
                        fontSize: '1rem'
                      }}>
                        {incident.title || incident.incident_id || `Incident ${idx + 1}`}
                      </div>
                      
                      <div style={{ 
                        display: 'flex', 
                        gap: '1rem',
                        fontSize: '0.85rem',
                        color: '#666',
                        marginBottom: '0.5rem'
                      }}>
                        <span>Score: <strong>{(incident.calculatedScore * 100).toFixed(1)}</strong></span>
                        <span>Impact: {(incident.impact * 100).toFixed(0)}%</span>
                        <span>Urgency: {(incident.urgency * 100).toFixed(0)}%</span>
                        <span>Confidence: {(incident.confidence * 100).toFixed(0)}%</span>
                        {incident.conflict > 0 && (
                          <span style={{ color: '#f44336' }}>
                            Conflict: {(incident.conflict * 100).toFixed(0)}%
                          </span>
                        )}
                      </div>

                      {/* Explanation */}
                      <div style={{
                        fontSize: '0.85rem',
                        color: hasChanged ? '#333' : '#999',
                        fontStyle: hasChanged ? 'normal' : 'italic',
                        padding: '0.5rem',
                        background: hasChanged ? 'rgba(255,255,255,0.7)' : 'transparent',
                        borderRadius: '4px',
                        marginTop: '0.5rem'
                      }}>
                        {incident.explanation}
                      </div>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}

export default WhatIfControl

