import React, { useState, useEffect, useMemo, useCallback } from 'react'

interface Incident {
  id: string
  title?: string
  incident_id?: string
  priority_score?: number
  confidence?: number
  conflict_score?: number
  impact?: number
  urgency?: number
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
  calculatedScore: number
  impact: number
  urgency: number
  confidence: number
  conflict: number
}

interface ScoredIncident extends RankedIncident {
  originalRank: number
  calculatedScore: number
}

const WEIGHT_THRESHOLDS = {
  CONFIDENCE_MIN: 0.2,
  CONFIDENCE_THRESHOLD: 0.7,
  IMPACT_MIN: 0.2,
  IMPACT_THRESHOLD: 0.6,
  URGENCY_MIN: 0.2,
  URGENCY_THRESHOLD: 0.6,
  CONFLICT_MIN: 0.05,
  CONFLICT_UP_THRESHOLD: 0.3,
  CONFLICT_DOWN_THRESHOLD: 0.5,
  IMPACT_DOWN_THRESHOLD: 0.4,
  URGENCY_DOWN_THRESHOLD: 0.4,
  CONFIDENCE_DOWN_THRESHOLD: 0.5,
} as const

const WEIGHT_LIMITS = {
  MIN_TOTAL: 0.5,
  MAX_TOTAL: 1.0,
  CONFLICT_MAX: 0.5,
} as const

const STYLES = {
  container: {
    padding: '1rem',
  },
  card: {
    background: '#fff',
    padding: '1.5rem',
    borderRadius: '8px',
    marginBottom: '2rem',
  },
  heading: {
    marginBottom: '1rem',
    color: '#333',
  },
  warningBox: {
    padding: '0.75rem',
    background: '#ffebee',
    borderRadius: '6px',
    marginBottom: '1rem',
    color: '#c62828',
    fontSize: '0.85rem',
  },
  sliderContainer: {
    marginBottom: '1.5rem',
  },
  sliderLabel: {
    display: 'flex',
    justifyContent: 'space-between',
    marginBottom: '0.5rem',
    fontSize: '0.9rem',
  },
  sliderLabelText: {
    fontWeight: '600',
  },
  sliderValue: {
    fontWeight: 'bold',
  },
  incidentList: {
    display: 'flex',
    flexDirection: 'column' as const,
    gap: '0.75rem',
  },
  incidentCard: {
    padding: '1rem',
    borderRadius: '8px',
    transition: 'all 0.3s',
  },
  incidentContent: {
    display: 'flex',
    alignItems: 'center',
    gap: '1rem',
  },
  rankDisplay: {
    minWidth: '60px',
    textAlign: 'center' as const,
  },
  rankNumber: {
    fontSize: '1.5rem',
    fontWeight: 'bold',
  },
  rankPrevious: {
    fontSize: '0.75rem',
    color: '#999',
    marginTop: '0.25rem',
  },
  rankArrow: {
    fontSize: '1.5rem',
  },
  incidentInfo: {
    flex: 1,
  },
  incidentTitle: {
    fontWeight: 'bold',
    marginBottom: '0.5rem',
    fontSize: '1rem',
  },
  incidentMetrics: {
    display: 'flex',
    gap: '1rem',
    fontSize: '0.85rem',
    color: '#666',
    marginBottom: '0.5rem',
  },
  incidentExplanation: {
    fontSize: '0.85rem',
    padding: '0.5rem',
    borderRadius: '4px',
    marginTop: '0.5rem',
  },
  emptyState: {
    padding: '2rem',
    textAlign: 'center' as const,
    color: '#999',
  },
} as const

function generateRankChangeExplanation(
  incident: ScoredIncident,
  impactWeight: number,
  urgencyWeight: number,
  confidenceWeight: number,
  conflictPenalty: number
): string {
  const rankChange = incident.rankChange

  if (rankChange > 0) {
    const reasons: string[] = []

    if (
      conflictPenalty > WEIGHT_THRESHOLDS.CONFLICT_MIN &&
      incident.conflict < WEIGHT_THRESHOLDS.CONFLICT_UP_THRESHOLD
    ) {
      reasons.push('low conflict score')
    }

    if (
      confidenceWeight > WEIGHT_THRESHOLDS.CONFIDENCE_MIN &&
      incident.confidence > WEIGHT_THRESHOLDS.CONFIDENCE_THRESHOLD
    ) {
      reasons.push('high confidence')
    }

    if (
      impactWeight > WEIGHT_THRESHOLDS.IMPACT_MIN &&
      incident.impact > WEIGHT_THRESHOLDS.IMPACT_THRESHOLD
    ) {
      reasons.push('high impact')
    }

    if (
      urgencyWeight > WEIGHT_THRESHOLDS.URGENCY_MIN &&
      incident.urgency > WEIGHT_THRESHOLDS.URGENCY_THRESHOLD
    ) {
      reasons.push('high urgency')
    }

    return reasons.length > 0
      ? `Rank improved by ${rankChange} because ${reasons.join(' and ')}`
      : `Rank improved by ${rankChange} due to weighted scoring`
  }

  if (rankChange < 0) {
    const reasons: string[] = []

    if (
      conflictPenalty > WEIGHT_THRESHOLDS.CONFLICT_MIN &&
      incident.conflict > WEIGHT_THRESHOLDS.CONFLICT_DOWN_THRESHOLD
    ) {
      reasons.push('high conflict penalty')
    }

    if (
      confidenceWeight > WEIGHT_THRESHOLDS.CONFIDENCE_MIN &&
      incident.confidence < WEIGHT_THRESHOLDS.CONFIDENCE_DOWN_THRESHOLD
    ) {
      reasons.push('low confidence')
    }

    if (
      impactWeight > WEIGHT_THRESHOLDS.IMPACT_MIN &&
      incident.impact < WEIGHT_THRESHOLDS.IMPACT_DOWN_THRESHOLD
    ) {
      reasons.push('low impact')
    }

    if (
      urgencyWeight > WEIGHT_THRESHOLDS.URGENCY_MIN &&
      incident.urgency < WEIGHT_THRESHOLDS.URGENCY_DOWN_THRESHOLD
    ) {
      reasons.push('low urgency')
    }

    return reasons.length > 0
      ? `Rank decreased by ${Math.abs(rankChange)} because ${reasons.join(' and ')}`
      : `Rank decreased by ${Math.abs(rankChange)} due to weighted scoring`
  }

  return 'Rank unchanged'
}

function calculateRankedIncidents(
  incidents: Incident[],
  impactWeight: number,
  urgencyWeight: number,
  confidenceWeight: number,
  conflictPenalty: number
): RankedIncident[] {
  if (!incidents || incidents.length === 0) {
    return []
  }

  const scored = incidents.map((incident, originalIndex): ScoredIncident => {
    const impact = incident.impact ?? incident.priority_score ?? 0.5
    const urgency = incident.urgency ?? incident.priority_score ?? 0.5
    const confidence = incident.confidence ?? 0.7
    const conflict = incident.conflict_score ?? 0.0

    const baseScore =
      impact * impactWeight +
      urgency * urgency
