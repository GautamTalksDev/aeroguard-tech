import { useState, useEffect } from 'react'
import seedIncidentsData from '../data/seedIncidents.json'

export interface Incident {
  incident_id: string
  title: string
  description: string
  priority_score: number
  conflict_score: number
  confidence: number
  signals?: any[]
  missing_evidence?: any[]
  hypotheses?: any[]
  key_signals?: any[]
  [key: string]: any
}

export function useSeedMode(enabled: boolean) {
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (enabled) {
      setLoading(true)
      // Simulate API delay
      setTimeout(() => {
        setIncidents(seedIncidentsData as Incident[])
        setLoading(false)
      }, 300)
    } else {
      setIncidents([])
    }
  }, [enabled])

  return { incidents, loading }
}

