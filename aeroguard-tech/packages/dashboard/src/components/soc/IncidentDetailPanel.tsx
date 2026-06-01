import React, { useState, useMemo, useEffect } from 'react'
import axios from 'axios'
import AnalystActions from '../AnalystActions'
import { Incident, Evidence, DecisionBundle } from '../../types/soc'
import { normalizeIncident } from '../../utils/incidentNormalizer'
import { updateIncidentStatus as updateIncidentStatusAPI, getDecisionBundlesForIncident } from '../../lib/api'
import SystemRecommendation from './SystemRecommendation'
import GatedActions from './GatedActions'
import DecisionLogViewer from './DecisionLogViewer'
import DemoProofDrawer from './DemoProofDrawer'

interface IncidentDetailPanelProps {
  incident: Incident | null
  onClose?: () => void
  onIncidentUpdate?: (incident: Incident) => void
  useLiveAPI?: boolean
}

interface ActivityLogEntry {
  id: string
  timestamp: string
  action: string
  message: string
  status?: string
}

interface TriageResult {
  confidence: number
  conflict_score: number
  hypotheses?: Array<{ description?: string } | string>
}

interface SimilarIncident {
  incident_id: string
  similarity_score: number
}

const DEMO_WALLET_ADDRESS = 'DemoAnalyst1111111111111111111111111'
const TRIAGE_API_ENDPOINT = '/api/v1/triage/triage/request'
const SIMILAR_INCIDENTS_ENDPOINT = '/api/v1/incidents'

export default function IncidentDetailPanel({
  incident,
  onClose,
  onIncidentUpdate,
  useLiveAPI = false
}: IncidentDetailPanelProps) {
  const [activityLog, setActivityLog] = useState<ActivityLogEntry[]>([])
  const [localIncident, setLocalIncident] = useState<Incident | null>(incident)
  const [triageResult, setTriageResult] = useState<TriageResult | null>(null)
  const [loadingTriage, setLoadingTriage] = useState(false)
  const [similarIncidents, setSimilarIncidents] = useState<SimilarIncident[]>([])
  const [loadingSimilar, setLoadingSimilar] = useState(false)
  const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
  const [loadingBundle, setLoadingBundle] = useState(false)
  const [bundleError, setBundleError] = useState<string | null>(null)
  const [decisionLogs, setDecisionLogs] = useState<Record<string, unknown>[]>([])
  const [loadingLogs, setLoadingLogs] = useState(false)

  React.useEffect(() => {
    setLocalIncident(incident)
  }, [incident])

  const normalizedIncident = useMemo(() => {
    return localIncident ? normalizeIncident(localIncident) : null
  }, [localIncident])

  useEffect(() => {
    const fetchData = async () => {
      if (!normalizedIncident || !useLiveAPI) {
        setDecisionBundle(null)
        setDecisionLogs([])
        return
      }

      const incidentId = normalizedIncident.incident_id || normalizedIncident.id

      setLoadingBundle(true)
      setBundleError(null)
      try {
        const bundles = await getDecisionBundlesForIncident(incidentId, 1)
        if (bundles && bundles.length > 0) {
          setDecisionBundle(bundles[0])
        } else {
          setDecisionBundle(null)
        }
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error'
        setBundleError(errorMessage)
        setDecisionBundle(null)
      } finally {
        setLoadingBundle(false)
      }

      setLoadingLogs(true)
      try {
        const response = await axios.get(`${SIMILAR_INCIDENTS_ENDPOINT}/${incidentId}`)
        if (response.data && response.data.decision_logs) {
          setDecisionLogs(response.data.decision_logs)
        }
      } catch (error) {
        setDecisionLogs([])
      } finally {
        setLoadingLogs(false)
      }
    }

    fetchData()
  }, [normalizedIncident?.id, useLiveAPI])

  const addActivityLog = (action: string, message: string, status?: string) => {
    const entry: ActivityLogEntry = {
      id: `log_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`,
      timestamp: new Date().toISOString(),
      action,
      message,
      status
    }
    setActivityLog(prev => [entry, ...prev])
  }

  const updateIncidentStatus = async (newStatus: Incident['status']) => {
    if (!normalizedIncident) return
    
    const updated = {
      ...normalizedIncident,
      status: newStatus
    }
    setLocalIncident(updated)
    
    if (useLiveAPI) {
      try {
        const apiUpdated = await updateIncidentStatusAPI(normalizedIncident.id, newStatus)
        setLocalIncident(apiUpdated)
        if (onIncidentUpdate) {
          onIncidentUpdate(apiUpdated)
        }
      } catch (error) {
        setLocalIncident(normalizedIncident)
        if (onIncidentUpdate) {
          onIncidentUpdate(updated)
        }
      }
    } else {
      if (onIncidentUpdate) {
        onIncidentUpdate(updated)
      }
    }
  }

  const handleRequestMoreEvidence = async () => {
    addActivityLog(
      'request_evidence',
      'Requested additional evidence for investigation',
      normalizedIncident?.status
    )
    await updateIncidentStatus('triaging')
  }

  const handleDispatchResponder = async () => {
    addActivityLog(
      'dispatch',
      'Dispatched responder to incident location',
      'dispatched'
    )
    await updateIncidentStatus('dispatched')
  }

  const handleFreezeDonationFlow = async () => {
    addActivityLog(
      'freeze',
      'Froze donation flow pending investigation',
      'flagged'
    )
    await updateIncidentStatus('flagged')
  }

  const handleRunTriage = async () => {
    if (!normalizedIncident) return
    
    const signals = normalizedIncident.signals || []
    if (signals.length === 0) {
      alert('No signals available for triage')
      return
    }

    setLoadingTriage(true)
    try {
      const incidentId = normalizedIncident.incident_id || normalizedIncident.id
      const response = await axios.post(TRIAGE_API_ENDPOINT, {
        request_id: `triage_${incidentId}`,
        signals: signals,
        context: {
          timeframe: 'realtime',
          domain: 'security',
          priority: normalizedIncident.priorityScore >= 75 ? 'high' : 'medium'
        }
      })
      setTriageResult(response.data)
    } catch (error) {
      const errorDetail = error instanceof Error 
        ? error.message 
        : 'Unknown error occurred'
      alert(`Triage failed: ${errorDetail}`)
    } finally {
      setLoadingTriage(false)
    }
  }

  const handleFindSimilar = async () => {
    if (!normalizedIncident) return
    
    setLoadingSimilar(true)
    try {
      const incidentId = normalizedIncident.incident_id || normalizedIncident.id
      const response = await axios.get(`${SIMILAR_INCIDENTS_ENDPOINT}/${incidentId}/similar?k=5`)
      setSimilarIncidents(response.data.similar_incidents || [])
    } catch (error) {
      const errorDetail = error instanceof Error 
        ? error.message 
        : 'Unknown error occurred'
      alert(`Failed to find similar incidents: ${
