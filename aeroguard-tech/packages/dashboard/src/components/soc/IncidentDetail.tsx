import { useState, useEffect, forwardRef, useImperativeHandle } from 'react'
import { Incident, DecisionBundle, DecisionLogEntry } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { AlertCircle, Clock, Shield, Activity, FileText, ChevronDown, ChevronUp, Code } from 'lucide-react'
import { updateIncidentStatus as updateIncidentStatusAPI, getDecisionBundlesForIncident } from '@/lib/api'
import {
  dispatchResponderAction,
  requestEvidenceAction,
  freezeAction
} from '@/lib/api-enhanced'
import { ActionModal, ActionResultModal, IncidentActionButtons } from './IncidentActionModals'
import axios from 'axios'
import { cn } from '@/lib/utils'

interface IncidentDetailProps {
  incident: Incident | null
  onIncidentUpdate?: (incident: Incident) => void
  useLiveAPI?: boolean
  loading?: boolean
  onTimelineUpdate?: (logEntry: DecisionLogEntry) => void
}

interface ResultModalState {
  isOpen: boolean
  success: boolean
  title: string
  message: string
}

interface Signal {
  signal_id?: string
  id?: string
  value?: number | string
}

interface EvidenceItem {
  id?: string
  evidence_id?: string
  timestamp?: string
  source?: string
  notes?: string
  imageUrl?: string
  sensorReadings?: Record<string, unknown>
}

const IncidentDetail = forwardRef<{ addLogEntry: (logEntry: DecisionLogEntry) => void }, IncidentDetailProps>(
  function IncidentDetail({
    incident,
    onIncidentUpdate,
    useLiveAPI = false,
    loading = false,
    onTimelineUpdate
  }, ref) {
  const [localIncident, setLocalIncident] = useState<Incident | null>(incident)
  const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
  const [loadingBundle, setLoadingBundle] = useState(false)
  const [decisionLogs, setDecisionLogs] = useState<DecisionLogEntry[]>([])
  const [loadingLogs, setLoadingLogs] = useState(false)
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set())
  const [expandedLogs, setExpandedLogs] = useState<Set<string>>(new Set())
  
  const [dispatchModal, setDispatchModal] = useState(false)
  const [evidenceModal, setEvidenceModal] = useState(false)
  const [freezeModal, setFreezeModal] = useState(false)
  const [resultModal, setResultModal] = useState<ResultModalState>({
    isOpen: false,
    success: false,
    title: '',
    message: ''
  })
  const [actionLoading, setActionLoading] = useState(false)

  useImperativeHandle(ref, () => ({
    addLogEntry: (logEntry: DecisionLogEntry) => {
      setDecisionLogs(prev => {
        if (prev.some(log => log.log_id === logEntry.log_id)) {
          return prev
        }
        return [logEntry, ...prev]
      })
    }
  }), [])

  useEffect(() => {
    setLocalIncident(incident)
  }, [incident])

  const normalizedIncident = localIncident ? normalizeIncident(localIncident) : null

  useEffect(() => {
    const fetchData = async () => {
      if (!normalizedIncident) {
        setDecisionBundle(null)
        setDecisionLogs([])
        return
      }

      const incidentId = normalizedIncident.incident_id || normalizedIncident.id

      if (useLiveAPI) {
        setLoadingBundle(true)
        try {
          const bundles = await getDecisionBundlesForIncident(incidentId, 1)
          if (bundles && bundles.length > 0) {
            setDecisionBundle(bundles[0])
          } else {
            setDecisionBundle(null)
          }
        } catch {
          setDecisionBundle(null)
        } finally {
          setLoadingBundle(false)
        }
      } else {
        if (normalizedIncident) {
          setDecisionBundle({
            bundle_id: `bundle_${incidentId}`,
            incident_id: incidentId,
            timestamp: normalizedIncident.updatedAt || normalizedIncident.createdAt || new Date().toISOString(),
            incidentAnalysis: {
              incident_type: normalizedIncident.title || 'Security Incident',
              severity: normalizedIncident.severity,
              confidence: normalizedIncident.confidence || 0.7,
              explanation: normalizedIncident.explanation || normalizedIncident.description || 'No explanation available',
              supporting_factors: (normalizedIncident.key_signals as Signal[] | undefined)?.map((s: Signal) => s.signal_id || s.id || '') || []
            },
            recommendedAction: 'monitor_only',
            consensus: {
              required: false,
              modelsAgree: true,
              votes: []
            },
            voice: {
              call_priority: 'medium',
              recipient_role: 'analyst',
              message: normalizedIncident.explanation || 'No message available'
            },
            meta: {
              prompt_version: '1.0',
              models_used: ['gemini-pro'],
              latency_ms: 250,
              createdAt: new Date().toISOString()
            }
          })
        }
      }

      setLoadingLogs(true)
      try {
        if (useLiveAPI) {
          const response = await axios.get(`/api/v1/incidents/${incidentId}`)
          if (response.data && response.data.decision_logs) {
            setDecisionLogs(response.data.decision_logs)
          } else {
            setDecisionLogs([])
          }
        } else {
          setDecisionLogs([
            {
              log_id: `log_${Date.now()}`,
              timestamp: normalizedIncident.createdAt || new Date().toISOString(),
              decision: 'incident_created',
              actor: {
                actor_id: 'system',
                actor_type: 'system'
              },
              reasoning: `Incident ${incidentId} was created`,
              confidence: normalizedIncident.confidence || 0.7
            }
          ])
        }
      } catch {
        setDecisionLogs([])
      } finally {
        setLoadingLogs(false)
      }
    }

    fetchData()
  }, [normalizedIncident?.id, useLiveAPI])

  const handleStatusChange = async (newStatus: Incident['status']) => {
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
        onIncidentUpdate?.(apiUpdated)
      } catch {
        setLocalIncident(normalizedIncident)
      }
    } else {
      onIncidentUpdate?.(updated)
    }
  }

  const handleDispatchAction = async (notes?: string) => {
    if (!normalizedIncident?.id) return
    
    setActionLoading(true)
    try {
      await dispatchResponderAction(normalizedIncident.id, notes)
      setResultModal({
        isOpen: true,
        success: true,
        title: '
