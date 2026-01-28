import React, { useState, useEffect } from 'react'
import axios from 'axios'

interface UncertaintyPanelProps {
  confidence?: number
  conflictScore?: number
  missingEvidenceCount?: number
  missingEvidence?: any[]
  onOverrideChange?: (override: number) => void
  onWhatIfAnalysis?: (weights: any) => void
  decisions?: any[]
}

function UncertaintyPanel({
  confidence = 0.5,
  conflictScore = 0.5,
  missingEvidenceCount = 0,
  missingEvidence = [],
  onOverrideChange,
  onWhatIfAnalysis,
  decisions = []
}: UncertaintyPanelProps) {
  const [analystOverride, setAnalystOverride] = useState<number>(confidence)
  const [whatIfResult, setWhatIfResult] = useState<any>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [overrideHistory, setOverrideHistory] = useState<Array<{timestamp: string, value: number}>>([])

  useEffect(() => {
    setAnalystOverride(confidence)
  }, [confidence])

  const handleOverrideChange = (value: number) => {
    setAnalystOverride(value)
    
    // Record override decision
    const overrideRecord = {
      timestamp: new Date().toISOString(),
      value: value,
      original_confidence: confidence,
      override_delta: value - confidence
    }
    
    setOverrideHistory(prev => [overrideRecord, ...prev].slice(0, 10))
    
    if (onOverrideChange) {
      onOverrideChange(value)
    }
  }

  const handleWhatIfAnalysis = async () => {
    if (!decisions || decisions.length === 0) {
      alert('No decisions available for what-if analysis')
      return
    }

    setIsAnalyzing(true)
    try {
      // Calculate new weights based on override
      const confidenceWeight = analystOverride
      const conflictWeight = 1 - conflictScore // Lower conflict = higher weight
      const evidenceWeight = 1 - (missingEvidenceCount / 10) // More evidence = higher weight

      const weights = {
        confidence: confidenceWeight,
        conflict: conflictWeight,
        evidence: evidenceWeight
      }

      // Call what-if API
      const response = await axios.post('/api/v1/whatif/analyze', {
        base_decisions: decisions,
        base_signals: [],
        scenario_changes: {
          confidence_override: analystOverride,
          weights: weights
        }
      })

      setWhatIfResult(response.data)
      
      if (onWhatIfAnalysis) {
        onWhatIfAnalysis(weights)
      }
    } catch (error: any) {
      console.error('What-if analysis error:', error)
      alert('What-if analysis failed: ' + (error.response?.data?.detail || error.message))
    } finally {
      setIsAnalyzing(false)
    }
  }

  const getConfidenceColor = (conf: number) => {
    if (conf >= 0.8) return '#4CAF50' // Green
    if (conf >= 0.6) return '#8BC34A' // Light green
    if (conf >= 0.4) return '#FFC107' // Yellow
    if (conf >= 0.2) return '#FF9800' // Orange
    return '#f44336' // Red
  }

  const getConflictColor = (conflict: number) => {
    if (conflict >= 0.8) return '#f44336' // Red
    if (conflict >= 0.6) return '#FF9800' // Orange
    if (conflict >= 0.4) return '#FFC107' // Yellow
    if (conflict >= 0.2) return '#8BC34A' // Light green
    return '#4CAF50' // Green
  }

  const getEvidenceColor = (count: number) => {
    if (count === 0) return '#4CAF50' // Green
    if (count <= 2) return '#8BC34A' // Light green
    if (count <= 4) return '#FFC107' // Yellow
    if (count <= 6) return '#FF9800' // Orange
    return '#f44336' // Red
  }

  return (
    <div style={{ padding: '1rem' }}>
      {/* Metrics Display */}
      <div style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(3, 1fr)', 
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        {/* Confidence */}
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          border: `2px solid ${getConfidenceColor(confidence)}`,
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '0.5rem' }}>
            Confidence
          </div>
          <div style={{ 
            fontSize: '2rem', 
            fontWeight: 'bold',
            color: getConfidenceColor(confidence)
          }}>
            {(confidence * 100).toFixed(1)}%
          </div>
          <div style={{ 
            width: '100%', 
            height: '8px', 
            background: '#eee', 
            borderRadius: '4px',
            marginTop: '0.5rem',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${confidence * 100}%`,
              height: '100%',
              background: getConfidenceColor(confidence),
              transition: 'all 0.3s'
            }} />
          </div>
        </div>

        {/* Conflict Score */}
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          border: `2px solid ${getConflictColor(conflictScore)}`,
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '0.5rem' }}>
            Conflict Score
          </div>
          <div style={{ 
            fontSize: '2rem', 
            fontWeight: 'bold',
            color: getConflictColor(conflictScore)
          }}>
            {(conflictScore * 100).toFixed(1)}%
          </div>
          <div style={{ 
            width: '100%', 
            height: '8px', 
            background: '#eee', 
            borderRadius: '4px',
            marginTop: '0.5rem',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${conflictScore * 100}%`,
              height: '100%',
              background: getConflictColor(conflictScore),
              transition: 'all 0.3s'
            }} />
          </div>
        </div>

        {/* Missing Evidence */}
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          border: `2px solid ${getEvidenceColor(missingEvidenceCount)}`,
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '0.5rem' }}>
            Missing Evidence
          </div>
          <div style={{ 
            fontSize: '2rem', 
            fontWeight: 'bold',
            color: getEvidenceColor(missingEvidenceCount)
          }}>
            {missingEvidenceCount}
          </div>
          <div style={{ fontSize: '0.75rem', color: '#999', marginTop: '0.5rem' }}>
            {missingEvidenceCount === 0 ? 'Complete' : 'Gaps identified'}
          </div>
        </div>
      </div>

      {/* Analyst Confidence Override */}
      <div style={{
        background: '#fff',
        padding: '1.5rem',
        borderRadius: '8px',
        marginBottom: '2rem',
        border: '2px solid #667eea'
      }}>
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>
          🎯 Analyst Confidence Override
        </h3>
        
        <div style={{ marginBottom: '1rem' }}>
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            marginBottom: '0.5rem',
            fontSize: '0.9rem'
          }}>
            <span>Original: {(confidence * 100).toFixed(1)}%</span>
            <span style={{ fontWeight: 'bold', color: '#667eea' }}>
              Override: {(analystOverride * 100).toFixed(1)}%
            </span>
            <span style={{ 
              color: analystOverride > confidence ? '#4CAF50' : analystOverride < confidence ? '#f44336' : '#666'
            }}>
              Δ: {((analystOverride - confidence) * 100).toFixed(1)}%
            </span>
          </div>
          
          <input
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={analystOverride}
            onChange={(e) => handleOverrideChange(parseFloat(e.target.value))}
            style={{
              width: '100%',
              height: '8px',
              borderRadius: '4px',
              background: `linear-gradient(to right, #f44336 0%, #FFC107 50%, #4CAF50 100%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
          
          <div style={{ 
            display: 'flex', 
            justifyContent: 'space-between',
            fontSize: '0.75rem',
            color: '#999',
            marginTop: '0.25rem'
          }}>
            <span>0%</span>
            <span>50%</span>
            <span>100%</span>
          </div>
        </div>

        <button
          onClick={handleWhatIfAnalysis}
          disabled={isAnalyzing || decisions.length === 0}
          style={{
            width: '100%',
            padding: '0.75rem',
            background: isAnalyzing ? '#ccc' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            fontSize: '1rem',
            fontWeight: '600',
            cursor: isAnalyzing ? 'not-allowed' : 'pointer',
            transition: 'all 0.3s'
          }}
        >
          {isAnalyzing ? 'Analyzing...' : '🔍 Run What-If Analysis'}
        </button>
      </div>

      {/* Override History */}
      {overrideHistory.length > 0 && (
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          marginBottom: '2rem'
        }}>
          <h4 style={{ marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666' }}>
            Override History
          </h4>
          <div style={{ maxHeight: '150px', overflowY: 'auto' }}>
            {overrideHistory.map((record, idx) => (
              <div key={idx} style={{
                padding: '0.5rem',
                background: idx === 0 ? '#f0f0f0' : 'transparent',
                borderRadius: '4px',
                fontSize: '0.85rem',
                marginBottom: '0.25rem'
              }}>
                <span style={{ fontWeight: 'bold' }}>
                  {(record.value * 100).toFixed(1)}%
                </span>
                {' '}
                <span style={{ color: '#999' }}>
                  (Δ{((record.value - record.original_confidence) * 100).toFixed(1)}%)
                </span>
                {' '}
                <span style={{ color: '#999', fontSize: '0.75rem' }}>
                  {new Date(record.timestamp).toLocaleTimeString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* What-If Results */}
      {whatIfResult && (
        <div style={{
          background: '#fff',
          padding: '1.5rem',
          borderRadius: '8px',
          border: '2px solid #4CAF50'
        }}>
          <h3 style={{ marginBottom: '1rem', color: '#333' }}>
            📊 What-If Analysis Results
          </h3>
          
          {whatIfResult.analysis?.ranked_decisions && (
            <div>
              <div style={{ 
                fontSize: '0.9rem', 
                color: '#666', 
                marginBottom: '1rem',
                padding: '0.75rem',
                background: '#f5f5f5',
                borderRadius: '6px'
              }}>
                <strong>New Ranking</strong> (with override: {(analystOverride * 100).toFixed(1)}%)
              </div>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {whatIfResult.analysis.ranked_decisions.map((decision: any, idx: number) => {
                  const originalRank = decisions.findIndex((d: any) => d.id === decision.id) + 1
                  const rankChange = originalRank - (idx + 1)
                  
                  return (
                    <div
                      key={decision.id || idx}
                      style={{
                        padding: '0.75rem',
                        background: rankChange !== 0 ? '#e8f5e9' : '#fff',
                        borderRadius: '6px',
                        border: rankChange !== 0 ? '2px solid #4CAF50' : '1px solid #ddd',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                      }}
                    >
                      <div style={{ flex: 1 }}>
                        <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                          #{idx + 1} {decision.title || decision.id || `Decision ${idx + 1}`}
                        </div>
                        <div style={{ fontSize: '0.85rem', color: '#666' }}>
                          Priority: {decision.priority_score?.toFixed(1) || 'N/A'} | 
                          Confidence: {((decision.confidence || 0) * 100).toFixed(1)}%
                        </div>
                      </div>
                      {rankChange !== 0 && (
                        <div style={{
                          padding: '0.25rem 0.75rem',
                          background: rankChange > 0 ? '#4CAF50' : '#f44336',
                          color: 'white',
                          borderRadius: '12px',
                          fontSize: '0.75rem',
                          fontWeight: 'bold'
                        }}>
                          {rankChange > 0 ? '↑' : '↓'} {Math.abs(rankChange)}
                        </div>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Missing Evidence Details */}
      {missingEvidence && missingEvidence.length > 0 && (
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          marginTop: '1rem'
        }}>
          <h4 style={{ marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666' }}>
            Missing Evidence Details
          </h4>
          <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
            {missingEvidence.map((evidence, idx) => (
              <div key={idx} style={{
                padding: '0.5rem',
                marginBottom: '0.5rem',
                background: '#f9f9f9',
                borderRadius: '4px',
                fontSize: '0.85rem'
              }}>
                <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                  {evidence.evidence_type || 'Unknown'}
                </div>
                <div style={{ color: '#666' }}>
                  {evidence.description || 'No description'}
                </div>
                {evidence.impact && (
                  <div style={{ 
                    marginTop: '0.25rem',
                    fontSize: '0.75rem',
                    color: evidence.impact === 'high' ? '#f44336' : 
                           evidence.impact === 'medium' ? '#FF9800' : '#666'
                  }}>
                    Impact: {evidence.impact}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default UncertaintyPanel

