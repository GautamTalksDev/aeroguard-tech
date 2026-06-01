import React, { useState, useEffect } from 'react'
import axios, { AxiosError } from 'axios'

interface MissingEvidence {
  evidence_type: string
  description: string
  impact?: 'high' | 'medium' | 'low'
}

interface Decision {
  id: string
  title?: string
  priority_score?: number
  confidence?: number
}

interface OverrideRecord {
  timestamp: string
  value: number
  original_confidence: number
  override_delta: number
}

interface WhatIfWeights {
  confidence: number
  conflict: number
  evidence: number
}

interface WhatIfResponse {
  analysis?: {
    ranked_decisions: Array<Decision & { priority_score: number; confidence: number }>
  }
}

interface UncertaintyPanelProps {
  confidence?: number
  conflictScore?: number
  missingEvidenceCount?: number
  missingEvidence?: MissingEvidence[]
  onOverrideChange?: (override: number) => void
  onWhatIfAnalysis?: (weights: WhatIfWeights) => void
  decisions?: Decision[]
}

const CONFIDENCE_THRESHOLDS = {
  high: 0.8,
  mediumHigh: 0.6,
  medium: 0.4,
  mediumLow: 0.2
}

const CONFLICT_THRESHOLDS = {
  high: 0.8,
  mediumHigh: 0.6,
  medium: 0.4,
  mediumLow: 0.2
}

const EVIDENCE_THRESHOLDS = {
  low: 0,
  mediumLow: 2,
  medium: 4,
  mediumHigh: 6
}

const COLOR_PALETTE = {
  green: '#4CAF50',
  lightGreen: '#8BC34A',
  yellow: '#FFC107',
  orange: '#FF9800',
  red: '#f44336',
  primary: '#667eea',
  secondary: '#764ba2',
  white: '#fff',
  lightGray: '#f5f5f5',
  mediumGray: '#999',
  darkGray: '#666',
  border: '#ddd'
}

const MAX_OVERRIDE_HISTORY = 10
const WHAT_IF_API_ENDPOINT = '/api/v1/whatif/analyze'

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
  const [whatIfResult, setWhatIfResult] = useState<WhatIfResponse | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [overrideHistory, setOverrideHistory] = useState<OverrideRecord[]>([])

  useEffect(() => {
    setAnalystOverride(confidence)
  }, [confidence])

  const getConfidenceColor = (conf: number): string => {
    if (conf >= CONFIDENCE_THRESHOLDS.high) return COLOR_PALETTE.green
    if (conf >= CONFIDENCE_THRESHOLDS.mediumHigh) return COLOR_PALETTE.lightGreen
    if (conf >= CONFIDENCE_THRESHOLDS.medium) return COLOR_PALETTE.yellow
    if (conf >= CONFIDENCE_THRESHOLDS.mediumLow) return COLOR_PALETTE.orange
    return COLOR_PALETTE.red
  }

  const getConflictColor = (conflict: number): string => {
    if (conflict >= CONFLICT_THRESHOLDS.high) return COLOR_PALETTE.red
    if (conflict >= CONFLICT_THRESHOLDS.mediumHigh) return COLOR_PALETTE.orange
    if (conflict >= CONFLICT_THRESHOLDS.medium) return COLOR_PALETTE.yellow
    if (conflict >= CONFLICT_THRESHOLDS.mediumLow) return COLOR_PALETTE.lightGreen
    return COLOR_PALETTE.green
  }

  const getEvidenceColor = (count: number): string => {
    if (count === EVIDENCE_THRESHOLDS.low) return COLOR_PALETTE.green
    if (count <= EVIDENCE_THRESHOLDS.mediumLow) return COLOR_PALETTE.lightGreen
    if (count <= EVIDENCE_THRESHOLDS.medium) return COLOR_PALETTE.yellow
    if (count <= EVIDENCE_THRESHOLDS.mediumHigh) return COLOR_PALETTE.orange
    return COLOR_PALETTE.red
  }

  const handleOverrideChange = (value: number): void => {
    setAnalystOverride(value)

    const overrideRecord: OverrideRecord = {
      timestamp: new Date().toISOString(),
      value,
      original_confidence: confidence,
      override_delta: value - confidence
    }

    setOverrideHistory(prev => [overrideRecord, ...prev].slice(0, MAX_OVERRIDE_HISTORY))

    if (onOverrideChange) {
      onOverrideChange(value)
    }
  }

  const handleWhatIfAnalysis = async (): Promise<void> => {
    if (!decisions || decisions.length === 0) {
      return
    }

    setIsAnalyzing(true)
    try {
      const confidenceWeight = analystOverride
      const conflictWeight = 1 - conflictScore
      const evidenceWeight = 1 - (missingEvidenceCount / 10)

      const weights: WhatIfWeights = {
        confidence: confidenceWeight,
        conflict: conflictWeight,
        evidence: evidenceWeight
      }

      const response = await axios.post<WhatIfResponse>(WHAT_IF_API_ENDPOINT, {
        base_decisions: decisions,
        base_signals: [],
        scenario_changes: {
          confidence_override: analystOverride,
          weights
        }
      })

      setWhatIfResult(response.data)

      if (onWhatIfAnalysis) {
        onWhatIfAnalysis(weights)
      }
    } catch (error) {
      const axiosError = error as AxiosError<{ detail?: string }>
      const errorMessage = axiosError.response?.data?.detail || axiosError.message || 'Unknown error'
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <div style={{ padding: '1rem' }}>
      {/* Metrics Display */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '1rem',
          marginBottom: '2rem'
        }}
      >
        {/* Confidence */}
        <div
          style={{
            background: COLOR_PALETTE.white,
            padding: '1rem',
            borderRadius: '8px',
            border: `2px solid ${getConfidenceColor(confidence)}`,
            textAlign: 'center'
          }}
        >
          <div style={{ fontSize: '0.85rem', color: COLOR_PALETTE.darkGray, marginBottom: '0.5rem' }}>
            Confidence
          </div>
          <div
            style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: getConfidenceColor(confidence)
            }}
          >
            {(confidence * 100).toFixed(1)}%
          </div>
          <div
            style={{
              width: '100%',
              height: '8px',
              background: '#eee',
              borderRadius: '4px',
              marginTop: '0.5rem',
              overflow: 'hidden'
            }}
          >
            <div
              style={{
                width: `${confidence * 100}%`,
                height: '100%',
                background: getConfidenceColor(confidence),
                transition: 'all 0.3s'
              }}
            />
          </div>
        </div>
