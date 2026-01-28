<<<<<<< HEAD
import React, { useState, useEffect, forwardRef, useImperativeHandle } from 'react'
=======
import { useState, useEffect, forwardRef, useImperativeHandle } from 'react'
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
import { Incident, DecisionBundle, DecisionLogEntry } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
<<<<<<< HEAD
import { AlertCircle, Clock, MapPin, Shield, Activity, FileText, CheckCircle2, ChevronDown, ChevronUp, Code } from 'lucide-react'
import { updateIncidentStatus as updateIncidentStatusAPI, fetchIncident, getDecisionBundlesForIncident } from '@/lib/api'
import axios from 'axios'
import { cn } from '@/lib/utils'

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'

=======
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

>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
interface IncidentDetailProps {
  incident: Incident | null
  onIncidentUpdate?: (incident: Incident) => void
  useLiveAPI?: boolean
  loading?: boolean
  onTimelineUpdate?: (logEntry: DecisionLogEntry) => void
}

const IncidentDetail = forwardRef<{ addLogEntry: (logEntry: DecisionLogEntry) => void }, IncidentDetailProps>(
  function IncidentDetail({
    incident,
    onIncidentUpdate,
    useLiveAPI = false,
    loading = false,
    onTimelineUpdate
  }, ref) {
<<<<<<< HEAD
    const [localIncident, setLocalIncident] = useState<Incident | null>(incident)
    const [isUpdating, setIsUpdating] = useState(false)
    const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
    const [loadingBundle, setLoadingBundle] = useState(false)
    const [decisionLogs, setDecisionLogs] = useState<DecisionLogEntry[]>([])
    const [loadingLogs, setLoadingLogs] = useState(false)
    const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set())
    const [expandedLogs, setExpandedLogs] = useState<Set<string>>(new Set())

    // Expose method to add log entry via ref
    useImperativeHandle(ref, () => ({
      addLogEntry: (logEntry: DecisionLogEntry) => {
        setDecisionLogs(prev => {
          // Check if already exists
          if (prev.some(log => log.log_id === logEntry.log_id)) {
            return prev
          }
          return [logEntry, ...prev]
        })
      }
    }), [])

    // Listen for timeline updates via callback
    useEffect(() => {
      if (onTimelineUpdate) {
        // Store callback for external calls
        // The callback will be called from parent when actions complete
      }
    }, [onTimelineUpdate])

    useEffect(() => {
      setLocalIncident(incident)
    }, [incident])

    const normalizedIncident = localIncident ? normalizeIncident(localIncident) : null

    // Fetch decision bundle and logs
    useEffect(() => {
      const fetchData = async () => {
        if (!normalizedIncident) {
          setDecisionBundle(null)
          setDecisionLogs([])
          return
        }

        const incidentId = normalizedIncident.incident_id || normalizedIncident.id

        // Fetch decision bundle
        if (useLiveAPI) {
          setLoadingBundle(true)
          try {
            const bundles = await getDecisionBundlesForIncident(incidentId, 1)
            if (bundles && bundles.length > 0) {
              setDecisionBundle(bundles[0])
            } else {
              setDecisionBundle(null)
            }
          } catch (error) {
            setDecisionBundle(null)
          } finally {
            setLoadingBundle(false)
          }
        } else {
          // Seed mode: create mock bundle from incident data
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
                supporting_factors: normalizedIncident.key_signals?.map((s: any) => s.signal_id || s) || []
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

        // Fetch decision logs
        setLoadingLogs(true)
        try {
          if (useLiveAPI) {
            try {
              const response = await axios.get(`${API_BASE}/incidents/${incidentId}`)
              if (response.data && response.data.decision_logs) {
                setDecisionLogs(response.data.decision_logs)
              } else {
                setDecisionLogs([])
              }
            } catch (error: any) {
              // Handle 404 gracefully - incident might not exist in backend
              if (error.response?.status === 404) {
                console.debug(`Incident ${incidentId} not found in backend, using empty logs`)
                setDecisionLogs([])
              } else {
                console.error(`Failed to fetch incident ${incidentId}:`, error)
                setDecisionLogs([])
              }
            }
          } else {
            // Seed mode: create mock logs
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
        } catch (error) {
          setDecisionLogs([])
        } finally {
          setLoadingLogs(false)
        }
      }

      fetchData()
    }, [normalizedIncident?.id, useLiveAPI])

    const handleStatusChange = async (newStatus: Incident['status']) => {
      if (!normalizedIncident) return

      setIsUpdating(true)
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
        } catch (error) {
          setLocalIncident(normalizedIncident)
        }
      } else {
        onIncidentUpdate?.(updated)
      }
      setIsUpdating(false)
    }

    const toggleSection = (section: string) => {
      setExpandedSections(prev => {
        const next = new Set(prev)
        if (next.has(section)) {
          next.delete(section)
        } else {
          next.add(section)
        }
        return next
      })
    }

    const toggleLog = (logId: string) => {
      setExpandedLogs(prev => {
        const next = new Set(prev)
        if (next.has(logId)) {
          next.delete(logId)
        } else {
          next.add(logId)
        }
        return next
      })
    }

    const getSeverityVariant = (severity: string): "default" | "destructive" | "secondary" | "outline" => {
      switch (severity.toLowerCase()) {
        case 'critical': return 'destructive'
        case 'high': return 'destructive'
        case 'medium': return 'default'
        case 'low': return 'secondary'
        default: return 'outline'
      }
    }

    const getStatusVariant = (status: string): "default" | "secondary" | "outline" => {
      switch (status.toLowerCase()) {
        case 'new': return 'default'
        case 'triaging': return 'default'
        case 'dispatched': return 'secondary'
        case 'resolved': return 'outline'
        case 'flagged': return 'destructive'
        default: return 'outline'
      }
    }

    const formatTime = (timestamp: string) => {
      try {
        return new Date(timestamp).toLocaleString()
      } catch {
        return 'Unknown'
      }
    }

    const formatRelativeTime = (timestamp: string) => {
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

    const getActionLabel = (action: string) => {
      const labels: Record<string, string> = {
        request_more_evidence: 'Request More Evidence',
        dispatch_responder: 'Dispatch Responder',
        freeze_donation_flow: 'Freeze Donation Flow',
        monitor_only: 'Monitor Only'
      }
      return labels[action] || action
    }

    const getActionColor = (action: string) => {
      const colors: Record<string, string> = {
        request_more_evidence: 'bg-muted',
        dispatch_responder: 'bg-blue-500',
        freeze_donation_flow: 'bg-orange-500',
        monitor_only: 'bg-success'
      }
      return colors[action] || 'bg-muted'
    }

    // Empty State
    if (!normalizedIncident && !loading) {
      return (
        <div className="h-full flex flex-col bg-panel" role="region" aria-label="Incident detail">
          <div className="px-4 py-3 border-b border-border">
            <h2 className="text-lg font-semibold text-foreground">Incident Detail</h2>
          </div>
          <div className="flex-1 flex items-center justify-center p-6">
            <div className="text-center max-w-sm animate-in fade-in duration-300">
              <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
                <AlertCircle className="w-8 h-8 text-muted-foreground" />
              </div>
              <h3 className="text-lg font-semibold text-foreground mb-2">No Incident Selected</h3>
              <p className="text-sm text-muted-foreground mb-4">
                Select an incident from the queue to view its details, analysis, and available actions.
              </p>
              <p className="text-xs text-muted-foreground">
                Use keyboard shortcuts <kbd className="px-1.5 py-0.5 bg-muted rounded text-xs">J</kbd> / <kbd className="px-1.5 py-0.5 bg-muted rounded text-xs">K</kbd> to navigate
              </p>
            </div>
          </div>
        </div>
      )
    }

    // Loading State
    if (loading && !normalizedIncident) {
      return (
        <div className="h-full flex flex-col bg-panel" role="status" aria-label="Loading incident details">
          <div className="px-4 py-3 border-b border-border">
            <Skeleton className="h-6 w-32" />
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            <Card>
              <CardHeader>
                <Skeleton className="h-6 w-3/4 mb-2" />
                <Skeleton className="h-4 w-1/2" />
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="h-4 w-5/6" />
                  <Skeleton className="h-4 w-4/6" />
                </div>
                <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border">
                  <Skeleton className="h-16 w-full" />
                  <Skeleton className="h-16 w-full" />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <Skeleton className="h-5 w-40" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-20 w-full" />
              </CardContent>
            </Card>
          </div>
        </div>
      )
    }

    if (!normalizedIncident) return null

    const priorityScore = Math.round((normalizedIncident.priorityScore || 0) * 100)
    const confidence = Math.round((normalizedIncident.confidence || 0) * 100)
    const missingEvidence = normalizedIncident.missing_evidence || []
    const signals = normalizedIncident.signals || normalizedIncident.key_signals || []
    const evidence = normalizedIncident.evidence || []

    return (
      <div className="h-full flex flex-col bg-panel">
        {/* Header */}
        <div className="px-4 py-3 border-b border-border bg-panel">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-lg font-semibold text-foreground truncate flex-1">
              {normalizedIncident.title}
            </h2>
            <div className="flex items-center gap-2 flex-shrink-0">
              <Badge variant={getSeverityVariant(normalizedIncident.severity)}>
                {normalizedIncident.severity}
              </Badge>
              <Badge variant={getStatusVariant(normalizedIncident.status)}>
                {normalizedIncident.status}
              </Badge>
            </div>
          </div>
          <div className="flex items-center gap-4 text-sm">
            <div className="flex items-center gap-1.5">
              <Activity className="w-4 h-4 text-muted-foreground" />
              <span className="text-muted-foreground">Priority:</span>
              <span className="font-semibold text-foreground">{priorityScore}%</span>
            </div>
            <div className="flex items-center gap-1.5">
              <Shield className="w-4 h-4 text-muted-foreground" />
              <span className="text-muted-foreground">Confidence:</span>
              <span className="font-semibold text-foreground">{confidence}%</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="text-xs text-muted-foreground">
                {normalizedIncident.incident_id || normalizedIncident.id}
              </span>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="overview" className="flex-1 flex flex-col overflow-hidden">
          <TabsList className="mx-4 mt-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="evidence">Evidence</TabsTrigger>
            <TabsTrigger value="timeline">Timeline</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
            {/* Recommendation Card */}
            {loadingBundle ? (
              <Card>
                <CardHeader>
                  <Skeleton className="h-5 w-3/4 mb-2" />
                  <Skeleton className="h-4 w-1/2" />
                </CardHeader>
              </Card>
            ) : decisionBundle ? (
              <Card className="border-l-4 border-l-primary">
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-base mb-1">System Recommendation</CardTitle>
                      <CardDescription>
                        {getActionLabel(decisionBundle.recommendedAction)}
                      </CardDescription>
                    </div>
                    <Badge className={cn("text-xs", getActionColor(decisionBundle.recommendedAction))}>
                      {Math.round((decisionBundle.incidentAnalysis?.confidence || 0) * 100)}% confidence
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <p className="text-sm text-foreground">
                    {decisionBundle.incidentAnalysis?.explanation || 'No explanation available'}
                  </p>
                  <button
                    onClick={() => toggleSection('recommendation-meta')}
                    className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {expandedSections.has('recommendation-meta') ? (
                      <ChevronUp className="w-3 h-3" />
                    ) : (
                      <ChevronDown className="w-3 h-3" />
                    )}
                    <span>Model & Timestamp</span>
                  </button>
                  {expandedSections.has('recommendation-meta') && (
                    <div className="pt-2 border-t border-border space-y-1 text-xs text-muted-foreground">
                      <div>Models: {decisionBundle.meta?.models_used?.join(', ') || 'N/A'}</div>
                      <div>Latency: {decisionBundle.meta?.latency_ms || 0}ms</div>
                      <div>Timestamp: {formatTime(decisionBundle.timestamp || decisionBundle.meta?.createdAt || new Date().toISOString())}</div>
                    </div>
                  )}
                </CardContent>
              </Card>
            ) : (
              <Card>
                <CardContent className="pt-6">
                  <p className="text-sm text-muted-foreground text-center">
                    No recommendation available. System analysis pending.
                  </p>
                </CardContent>
              </Card>
            )}

            {/* Competing Signals */}
            {signals.length > 0 && (
              <Card>
                <CardHeader>
                  <button
                    onClick={() => toggleSection('competing-signals')}
                    className="flex items-center justify-between w-full text-left"
                  >
                    <CardTitle className="text-base">Competing Signals</CardTitle>
                    {expandedSections.has('competing-signals') ? (
                      <ChevronUp className="w-4 h-4 text-muted-foreground" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-muted-foreground" />
                    )}
                  </button>
                </CardHeader>
                {expandedSections.has('competing-signals') && (
                  <CardContent>
                    <div className="space-y-2">
                      {signals.slice(0, 5).map((signal: any, idx: number) => {
                        const signalId = signal.signal_id || signal.id || `signal-${idx}`
                        return (
                          <div key={signalId} className="flex items-center justify-between p-2 bg-muted rounded-md">
                            <span className="text-sm text-foreground">
                              {signal.signal_id || signal.id || `Signal ${idx + 1}`}
                            </span>
                            {signal.value !== undefined && (
                              <Badge variant="outline" className="text-xs">
                                {typeof signal.value === 'number' ? `${Math.round(signal.value * 100)}%` : signal.value}
                              </Badge>
                            )}
                          </div>
                        )
                      })}
                      {signals.length > 5 && (
                        <p className="text-xs text-muted-foreground pt-2">
                          +{signals.length - 5} more signals
                        </p>
                      )}
                    </div>
                  </CardContent>
                )}
              </Card>
            )}

            {/* Missing Evidence Checklist */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">What Evidence is Missing</CardTitle>
              </CardHeader>
              <CardContent>
                {missingEvidence.length > 0 ? (
                  <div className="space-y-2">
                    {missingEvidence.map((item: any, idx: number) => {
                      const itemId = typeof item === 'string' ? item : (item.id || item.type || item.description || `evidence-${idx}`)
                      return (
                        <div key={itemId} className="flex items-start gap-2 p-2 border border-border rounded-md">
                          <div className="w-4 h-4 border-2 border-muted-foreground rounded mt-0.5 flex-shrink-0" />
                          <span className="text-sm text-foreground flex-1">
                            {typeof item === 'string' ? item : item.type || item.description || `Evidence ${idx + 1}`}
                          </span>
                        </div>
                      )
                    })}
                  </div>
                ) : (
                  <p className="text-sm text-muted-foreground">
                    No missing evidence identified. All required evidence has been collected.
                  </p>
                )}
              </CardContent>
            </Card>

            {/* Description */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Description</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-foreground">
                  {normalizedIncident.description || normalizedIncident.explanation || 'No description available'}
                </p>
              </CardContent>
            </Card>

            {/* Metadata */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Metadata</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Created</div>
                    <div className="text-sm text-foreground">
                      {formatTime(normalizedIncident.createdAt || normalizedIncident.created_at || new Date().toISOString())}
                    </div>
                  </div>
                  {(normalizedIncident.updatedAt || normalizedIncident.updated_at) && (
                    <div>
                      <div className="text-xs text-muted-foreground mb-1">Updated</div>
                      <div className="text-sm text-foreground">
                        {formatTime(normalizedIncident.updatedAt || normalizedIncident.updated_at)}
                      </div>
                    </div>
                  )}
                </div>
                {normalizedIncident.location && (
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Location</div>
                    <div className="text-sm text-foreground">
                      {normalizedIncident.location.label ||
                        `${normalizedIncident.location.lat.toFixed(4)}, ${normalizedIncident.location.lng.toFixed(4)}`}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Evidence Tab */}
          <TabsContent value="evidence" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
            {evidence.length > 0 ? (
              evidence.map((item: any, idx: number) => {
                const evidenceId = item.id || item.evidence_id || `evidence-${idx}`
                return (
                  <Card key={evidenceId}>
                    <CardHeader>
                      <CardTitle className="text-base">
                        {item.id || item.evidence_id || `Evidence ${idx + 1}`}
                      </CardTitle>
                      {item.timestamp && (
                        <CardDescription>
                          {formatTime(item.timestamp)}
                        </CardDescription>
                      )}
                    </CardHeader>
                    <CardContent className="space-y-2">
                      {item.source && (
                        <div>
                          <span className="text-xs text-muted-foreground">Source: </span>
                          <span className="text-sm text-foreground">{item.source}</span>
                        </div>
                      )}
                      {item.notes && (
                        <p className="text-sm text-foreground">{item.notes}</p>
                      )}
                      {item.imageUrl && (
                        <div className="mt-2">
                          <img src={item.imageUrl} alt="Evidence" className="max-w-full rounded-md" />
                        </div>
                      )}
                      {item.sensorReadings && (
                        <div className="mt-2 p-2 bg-muted rounded-md">
                          <div className="text-xs text-muted-foreground mb-1">Sensor Data</div>
                          <pre className="text-xs text-foreground overflow-auto">
                            {JSON.stringify(item.sensorReadings, null, 2)}
                          </pre>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                )
              })
            ) : (
              <Card>
                <CardContent className="pt-6">
                  <div className="text-center">
                    <FileText className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                    <p className="text-sm text-muted-foreground">
                      No evidence collected yet. Evidence will appear here as it becomes available.
                    </p>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Timeline Tab */}
          <TabsContent value="timeline" className="flex-1 overflow-y-auto p-4 space-y-3 mt-0">
            {loadingLogs ? (
              <Card>
                <CardHeader>
                  <Skeleton className="h-5 w-3/4" />
                </CardHeader>
                <CardContent>
                  <Skeleton className="h-4 w-full mb-2" />
                  <Skeleton className="h-4 w-5/6" />
                </CardContent>
              </Card>
            ) : decisionLogs.length > 0 ? (
              <>
                {decisionLogs
                  .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
                  .map((log) => (
                    <Card key={log.log_id || `log-${log.timestamp}-${log.decision}`}>
                      <CardHeader>
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <Badge variant={log.actor.actor_type === 'system' ? 'secondary' : 'default'} className="text-xs">
                                {log.actor.actor_type}
                              </Badge>
                              <span className="text-sm font-semibold text-foreground">
                                {log.decision}
                              </span>
                            </div>
                            <CardDescription className="flex items-center gap-1.5">
                              <Clock className="w-3 h-3" />
                              {formatRelativeTime(log.timestamp)}
                            </CardDescription>
                          </div>
                          <button
                            onClick={() => toggleLog(log.log_id)}
                            className="text-muted-foreground hover:text-foreground transition-colors"
                          >
                            {expandedLogs.has(log.log_id) ? (
                              <ChevronUp className="w-4 h-4" />
                            ) : (
                              <ChevronDown className="w-4 h-4" />
                            )}
                          </button>
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-2">
                        <p className="text-sm text-foreground">{log.reasoning}</p>
                        {log.confidence !== undefined && (
                          <div className="flex items-center gap-2">
                            <span className="text-xs text-muted-foreground">Confidence:</span>
                            <Badge variant="outline" className="text-xs">
                              {Math.round(log.confidence * 100)}%
                            </Badge>
                          </div>
                        )}
                        {expandedLogs.has(log.log_id) && (
                          <div className="mt-3 pt-3 border-t border-border">
                            <div className="flex items-center gap-2 mb-2">
                              <Code className="w-4 h-4 text-muted-foreground" />
                              <span className="text-xs font-medium text-muted-foreground">Raw JSON</span>
                            </div>
                            <pre className="text-xs bg-muted p-2 rounded-md overflow-auto max-h-64">
                              {JSON.stringify(log, null, 2)}
                            </pre>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  ))}
              </>
            ) : (
              <Card>
                <CardContent className="pt-6">
                  <div className="text-center">
                    <Activity className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                    <p className="text-sm text-muted-foreground">
                      No timeline entries yet. Activity will appear here as actions are taken.
                    </p>
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    )
  })
=======
  const [localIncident, setLocalIncident] = useState<Incident | null>(incident)
  const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
  const [loadingBundle, setLoadingBundle] = useState(false)
  const [decisionLogs, setDecisionLogs] = useState<DecisionLogEntry[]>([])
  const [loadingLogs, setLoadingLogs] = useState(false)
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set())
  const [expandedLogs, setExpandedLogs] = useState<Set<string>>(new Set())
  
  // ✓ AC: Action modals for all incident actions
  const [dispatchModal, setDispatchModal] = useState(false)
  const [evidenceModal, setEvidenceModal] = useState(false)
  const [freezeModal, setFreezeModal] = useState(false)
  const [resultModal, setResultModal] = useState<{ isOpen: boolean; success: boolean; title: string; message: string }>({
    isOpen: false,
    success: false,
    title: '',
    message: ''
  })
  const [actionLoading, setActionLoading] = useState(false)

  // Expose method to add log entry via ref
  useImperativeHandle(ref, () => ({
    addLogEntry: (logEntry: DecisionLogEntry) => {
      setDecisionLogs(prev => {
        // Check if already exists
        if (prev.some(log => log.log_id === logEntry.log_id)) {
          return prev
        }
        return [logEntry, ...prev]
      })
    }
  }), [])

  // Listen for timeline updates via callback
  useEffect(() => {
    if (onTimelineUpdate) {
      // Store callback for external calls
      // The callback will be called from parent when actions complete
    }
  }, [onTimelineUpdate])

  useEffect(() => {
    setLocalIncident(incident)
  }, [incident])

  const normalizedIncident = localIncident ? normalizeIncident(localIncident) : null

  // Fetch decision bundle and logs
  useEffect(() => {
    const fetchData = async () => {
      if (!normalizedIncident) {
        setDecisionBundle(null)
        setDecisionLogs([])
        return
      }

      const incidentId = normalizedIncident.incident_id || normalizedIncident.id

      // Fetch decision bundle
      if (useLiveAPI) {
        setLoadingBundle(true)
        try {
          const bundles = await getDecisionBundlesForIncident(incidentId, 1)
          if (bundles && bundles.length > 0) {
            setDecisionBundle(bundles[0])
          } else {
            setDecisionBundle(null)
          }
        } catch (error) {
          setDecisionBundle(null)
        } finally {
          setLoadingBundle(false)
        }
      } else {
        // Seed mode: create mock bundle from incident data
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
              supporting_factors: normalizedIncident.key_signals?.map((s: any) => s.signal_id || s) || []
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

      // Fetch decision logs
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
          // Seed mode: create mock logs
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
      } catch (error) {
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
      } catch (error) {
        setLocalIncident(normalizedIncident)
      }
    } else {
      onIncidentUpdate?.(updated)
    }
  }

  // ✓ AC: Handle dispatch responder action via modal
  const handleDispatchAction = async (notes?: string) => {
    if (!normalizedIncident?.id) return
    
    setActionLoading(true)
    try {
      await dispatchResponderAction(normalizedIncident.id, notes)
      setResultModal({
        isOpen: true,
        success: true,
        title: 'Responder Dispatched',
        message: `Responder has been dispatched to handle incident ${normalizedIncident.id}`
      })
      // Update incident status to 'dispatched'
      await handleStatusChange('dispatched')
      setDispatchModal(false)
    } catch (error) {
      console.error('Dispatch action failed:', error)
      setResultModal({
        isOpen: true,
        success: false,
        title: 'Dispatch Failed',
        message: error instanceof Error ? error.message : 'Failed to dispatch responder'
      })
    } finally {
      setActionLoading(false)
    }
  }

  // ✓ AC: Handle request evidence action via modal
  const handleRequestEvidenceAction = async (notes?: string) => {
    if (!normalizedIncident?.id) return
    
    setActionLoading(true)
    try {
      await requestEvidenceAction(normalizedIncident.id, notes)
      setResultModal({
        isOpen: true,
        success: true,
        title: 'Evidence Request Sent',
        message: `Evidence collection has been initiated for incident ${normalizedIncident.id}`
      })
      setEvidenceModal(false)
    } catch (error) {
      console.error('Evidence request failed:', error)
      setResultModal({
        isOpen: true,
        success: false,
        title: 'Evidence Request Failed',
        message: error instanceof Error ? error.message : 'Failed to request evidence'
      })
    } finally {
      setActionLoading(false)
    }
  }

  // ✓ AC: Handle freeze action via modal
  const handleFreezeAction = async (notes?: string) => {
    if (!normalizedIncident?.id) return
    
    setActionLoading(true)
    try {
      await freezeAction(normalizedIncident.id, notes)
      setResultModal({
        isOpen: true,
        success: true,
        title: 'Incident Frozen',
        message: `Incident ${normalizedIncident.id} has been frozen pending investigation`
      })
      // Update incident status to 'flagged'
      await handleStatusChange('flagged')
      setFreezeModal(false)
    } catch (error) {
      console.error('Freeze action failed:', error)
      setResultModal({
        isOpen: true,
        success: false,
        title: 'Freeze Failed',
        message: error instanceof Error ? error.message : 'Failed to freeze incident'
      })
    } finally {
      setActionLoading(false)
    }
  }

  const toggleSection = (section: string) => {
    setExpandedSections(prev => {
      const next = new Set(prev)
      if (next.has(section)) {
        next.delete(section)
      } else {
        next.add(section)
      }
      return next
    })
  }

  const toggleLog = (logId: string) => {
    setExpandedLogs(prev => {
      const next = new Set(prev)
      if (next.has(logId)) {
        next.delete(logId)
      } else {
        next.add(logId)
      }
      return next
    })
  }

  const getSeverityVariant = (severity: string): "default" | "destructive" | "secondary" | "outline" => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'destructive'
      case 'high': return 'destructive'
      case 'medium': return 'default'
      case 'low': return 'secondary'
      default: return 'outline'
    }
  }

  const getStatusVariant = (status: string): "default" | "secondary" | "outline" | "destructive" => {
    switch (status.toLowerCase()) {
      case 'new': return 'default'
      case 'triaging': return 'default'
      case 'dispatched': return 'secondary'
      case 'resolved': return 'outline'
      case 'flagged': return 'destructive'
      default: return 'outline'
    }
  }

  const formatTime = (timestamp: string) => {
    try {
      return new Date(timestamp).toLocaleString()
    } catch {
      return 'Unknown'
    }
  }

  const formatRelativeTime = (timestamp: string) => {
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

  const getActionLabel = (action: string) => {
    const labels: Record<string, string> = {
      request_more_evidence: 'Request More Evidence',
      dispatch_responder: 'Dispatch Responder',
      freeze_donation_flow: 'Freeze Donation Flow',
      monitor_only: 'Monitor Only'
    }
    return labels[action] || action
  }

  const getActionColor = (action: string) => {
    const colors: Record<string, string> = {
      request_more_evidence: 'bg-muted',
      dispatch_responder: 'bg-blue-500',
      freeze_donation_flow: 'bg-orange-500',
      monitor_only: 'bg-success'
    }
    return colors[action] || 'bg-muted'
  }

  // Empty State
  if (!normalizedIncident && !loading) {
    return (
      <div className="h-full flex flex-col bg-panel" role="region" aria-label="Incident detail">
        <div className="px-4 py-3 border-b border-border">
          <h2 className="text-lg font-semibold text-foreground">Incident Detail</h2>
        </div>
        <div className="flex-1 flex items-center justify-center p-6">
          <div className="text-center max-w-sm animate-in fade-in duration-300">
            <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
              <AlertCircle className="w-8 h-8 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-2">No Incident Selected</h3>
            <p className="text-sm text-muted-foreground mb-4">
              Select an incident from the queue to view its details, analysis, and available actions.
            </p>
            <p className="text-xs text-muted-foreground">
              Use keyboard shortcuts <kbd className="px-1.5 py-0.5 bg-muted rounded text-xs">J</kbd> / <kbd className="px-1.5 py-0.5 bg-muted rounded text-xs">K</kbd> to navigate
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Loading State
  if (loading && !normalizedIncident) {
    return (
      <div className="h-full flex flex-col bg-panel" role="status" aria-label="Loading incident details">
        <div className="px-4 py-3 border-b border-border">
          <Skeleton className="h-6 w-32" />
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          <Card>
            <CardHeader>
              <Skeleton className="h-6 w-3/4 mb-2" />
              <Skeleton className="h-4 w-1/2" />
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-5/6" />
                <Skeleton className="h-4 w-4/6" />
              </div>
              <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border">
                <Skeleton className="h-16 w-full" />
                <Skeleton className="h-16 w-full" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <Skeleton className="h-5 w-40" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-20 w-full" />
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  if (!normalizedIncident) return null

  const priorityScore = Math.round((normalizedIncident.priorityScore || 0) * 100)
  const confidence = Math.round((normalizedIncident.confidence || 0) * 100)
  const missingEvidence = normalizedIncident.missing_evidence || []
  const signals = normalizedIncident.signals || normalizedIncident.key_signals || []
  const evidence = normalizedIncident.evidence || []

  return (
    <div className="h-full flex flex-col bg-panel">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border bg-panel">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-lg font-semibold text-foreground truncate flex-1">
            {normalizedIncident.title}
          </h2>
          <div className="flex items-center gap-2 flex-shrink-0">
            <Badge variant={getSeverityVariant(normalizedIncident.severity)}>
              {normalizedIncident.severity}
            </Badge>
            <Badge variant={getStatusVariant(normalizedIncident.status)}>
              {normalizedIncident.status}
            </Badge>
          </div>
        </div>
        <div className="flex items-center gap-4 text-sm">
          <div className="flex items-center gap-1.5">
            <Activity className="w-4 h-4 text-muted-foreground" />
            <span className="text-muted-foreground">Priority:</span>
            <span className="font-semibold text-foreground">{priorityScore}%</span>
          </div>
          <div className="flex items-center gap-1.5">
            <Shield className="w-4 h-4 text-muted-foreground" />
            <span className="text-muted-foreground">Confidence:</span>
            <span className="font-semibold text-foreground">{confidence}%</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="text-xs text-muted-foreground">
              {normalizedIncident.incident_id || normalizedIncident.id}
            </span>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="overview" className="flex-1 flex flex-col overflow-hidden">
        <TabsList className="mx-4 mt-4">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="evidence">Evidence</TabsTrigger>
          <TabsTrigger value="timeline">Timeline</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
          {/* Recommendation Card */}
          {loadingBundle ? (
            <Card>
              <CardHeader>
                <Skeleton className="h-5 w-3/4 mb-2" />
                <Skeleton className="h-4 w-1/2" />
              </CardHeader>
            </Card>
          ) : decisionBundle ? (
            <Card className="border-l-4 border-l-primary">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-base mb-1">System Recommendation</CardTitle>
                    <CardDescription>
                      {getActionLabel(decisionBundle.recommendedAction)}
                    </CardDescription>
                  </div>
                  <Badge className={cn("text-xs", getActionColor(decisionBundle.recommendedAction))}>
                    {Math.round((decisionBundle.incidentAnalysis?.confidence || 0) * 100)}% confidence
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-sm text-foreground">
                  {decisionBundle.incidentAnalysis?.explanation || 'No explanation available'}
                </p>
                <button
                  onClick={() => toggleSection('recommendation-meta')}
                  className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
                >
                  {expandedSections.has('recommendation-meta') ? (
                    <ChevronUp className="w-3 h-3" />
                  ) : (
                    <ChevronDown className="w-3 h-3" />
                  )}
                  <span>Model & Timestamp</span>
                </button>
                {expandedSections.has('recommendation-meta') && (
                  <div className="pt-2 border-t border-border space-y-1 text-xs text-muted-foreground">
                    <div>Models: {decisionBundle.meta?.models_used?.join(', ') || 'N/A'}</div>
                    <div>Latency: {decisionBundle.meta?.latency_ms || 0}ms</div>
                    <div>Timestamp: {formatTime(decisionBundle.timestamp || decisionBundle.meta?.createdAt || new Date().toISOString())}</div>
                  </div>
                )}
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground text-center">
                  No recommendation available. System analysis pending.
                </p>
              </CardContent>
            </Card>
          )}

          {/* Competing Signals */}
          {signals.length > 0 && (
            <Card>
              <CardHeader>
                <button
                  onClick={() => toggleSection('competing-signals')}
                  className="flex items-center justify-between w-full text-left"
                >
                  <CardTitle className="text-base">Competing Signals</CardTitle>
                  {expandedSections.has('competing-signals') ? (
                    <ChevronUp className="w-4 h-4 text-muted-foreground" />
                  ) : (
                    <ChevronDown className="w-4 h-4 text-muted-foreground" />
                  )}
                </button>
              </CardHeader>
              {expandedSections.has('competing-signals') && (
                <CardContent>
                  <div className="space-y-2">
                    {signals.slice(0, 5).map((signal: any, idx: number) => (
                      <div key={idx} className="flex items-center justify-between p-2 bg-muted rounded-md">
                        <span className="text-sm text-foreground">
                          {signal.signal_id || signal.id || `Signal ${idx + 1}`}
                        </span>
                        {signal.value !== undefined && (
                          <Badge variant="outline" className="text-xs">
                            {typeof signal.value === 'number' ? `${Math.round(signal.value * 100)}%` : signal.value}
                          </Badge>
                        )}
                      </div>
                    ))}
                    {signals.length > 5 && (
                      <p className="text-xs text-muted-foreground pt-2">
                        +{signals.length - 5} more signals
                      </p>
                    )}
                  </div>
                </CardContent>
              )}
            </Card>
          )}

          {/* Missing Evidence Checklist */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">What Evidence is Missing</CardTitle>
            </CardHeader>
            <CardContent>
              {missingEvidence.length > 0 ? (
                <div className="space-y-2">
                  {missingEvidence.map((item: any, idx: number) => (
                    <div key={idx} className="flex items-start gap-2 p-2 border border-border rounded-md">
                      <div className="w-4 h-4 border-2 border-muted-foreground rounded mt-0.5 flex-shrink-0" />
                      <span className="text-sm text-foreground flex-1">
                        {typeof item === 'string' ? item : item.type || item.description || `Evidence ${idx + 1}`}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">
                  No missing evidence identified. All required evidence has been collected.
                </p>
              )}
            </CardContent>
          </Card>

          {/* Description */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Description</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-foreground">
                {normalizedIncident.description || normalizedIncident.explanation || 'No description available'}
              </p>
            </CardContent>
          </Card>

          {/* Metadata */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Metadata</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <div className="text-xs text-muted-foreground mb-1">Created</div>
                  <div className="text-sm text-foreground">
                    {formatTime(normalizedIncident.createdAt || normalizedIncident.created_at || new Date().toISOString())}
                  </div>
                </div>
                {(normalizedIncident.updatedAt || normalizedIncident.updated_at) && (
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Updated</div>
                    <div className="text-sm text-foreground">
                      {formatTime(normalizedIncident.updatedAt || normalizedIncident.updated_at)}
                    </div>
                  </div>
                )}
              </div>
              {normalizedIncident.location && (
                <div>
                  <div className="text-xs text-muted-foreground mb-1">Location</div>
                  <div className="text-sm text-foreground">
                    {normalizedIncident.location.label || 
                     `${normalizedIncident.location.lat.toFixed(4)}, ${normalizedIncident.location.lng.toFixed(4)}`}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Evidence Tab */}
        <TabsContent value="evidence" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
          {evidence.length > 0 ? (
            evidence.map((item: any, idx: number) => (
              <Card key={idx}>
                <CardHeader>
                  <CardTitle className="text-base">
                    {item.id || item.evidence_id || `Evidence ${idx + 1}`}
                  </CardTitle>
                  {item.timestamp && (
                    <CardDescription>
                      {formatTime(item.timestamp)}
                    </CardDescription>
                  )}
                </CardHeader>
                <CardContent className="space-y-2">
                  {item.source && (
                    <div>
                      <span className="text-xs text-muted-foreground">Source: </span>
                      <span className="text-sm text-foreground">{item.source}</span>
                    </div>
                  )}
                  {item.notes && (
                    <p className="text-sm text-foreground">{item.notes}</p>
                  )}
                  {item.imageUrl && (
                    <div className="mt-2">
                      <img src={item.imageUrl} alt="Evidence" className="max-w-full rounded-md" />
                    </div>
                  )}
                  {item.sensorReadings && (
                    <div className="mt-2 p-2 bg-muted rounded-md">
                      <div className="text-xs text-muted-foreground mb-1">Sensor Data</div>
                      <pre className="text-xs text-foreground overflow-auto">
                        {JSON.stringify(item.sensorReadings, null, 2)}
                      </pre>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))
          ) : (
            <Card>
              <CardContent className="pt-6">
                <div className="text-center">
                  <FileText className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-sm text-muted-foreground">
                    No evidence collected yet. Evidence will appear here as it becomes available.
                  </p>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Timeline Tab */}
        <TabsContent value="timeline" className="flex-1 overflow-y-auto p-4 space-y-3 mt-0">
          {loadingLogs ? (
            <Card>
              <CardHeader>
                <Skeleton className="h-5 w-3/4" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-4 w-full mb-2" />
                <Skeleton className="h-4 w-5/6" />
              </CardContent>
            </Card>
          ) : decisionLogs.length > 0 ? (
            decisionLogs
              .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
              .map((log) => (
                <Card key={log.log_id}>
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <Badge variant={log.actor.actor_type === 'system' ? 'secondary' : 'default'} className="text-xs">
                            {log.actor.actor_type}
                          </Badge>
                          <span className="text-sm font-semibold text-foreground">
                            {log.decision}
                          </span>
                        </div>
                        <CardDescription className="flex items-center gap-1.5">
                          <Clock className="w-3 h-3" />
                          {formatRelativeTime(log.timestamp)}
                        </CardDescription>
                      </div>
                      <button
                        onClick={() => toggleLog(log.log_id)}
                        className="text-muted-foreground hover:text-foreground transition-colors"
                      >
                        {expandedLogs.has(log.log_id) ? (
                          <ChevronUp className="w-4 h-4" />
                        ) : (
                          <ChevronDown className="w-4 h-4" />
                        )}
                      </button>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    <p className="text-sm text-foreground">{log.reasoning}</p>
                    {log.confidence !== undefined && (
                      <div className="flex items-center gap-2">
                        <span className="text-xs text-muted-foreground">Confidence:</span>
                        <Badge variant="outline" className="text-xs">
                          {Math.round(log.confidence * 100)}%
                        </Badge>
                      </div>
                    )}
                    {expandedLogs.has(log.log_id) && (
                      <div className="mt-3 pt-3 border-t border-border">
                        <div className="flex items-center gap-2 mb-2">
                          <Code className="w-4 h-4 text-muted-foreground" />
                          <span className="text-xs font-medium text-muted-foreground">Raw JSON</span>
                        </div>
                        <pre className="text-xs bg-muted p-2 rounded-md overflow-auto max-h-64">
                          {JSON.stringify(log, null, 2)}
                        </pre>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))
          ) : (
            <Card>
              <CardContent className="pt-6">
                <div className="text-center">
                  <Activity className="w-12 h-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-sm text-muted-foreground">
                    No timeline entries yet. Activity will appear here as actions are taken.
                  </p>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      {/* ✓ AC: Action modals for all incident actions */}
      <ActionModal
        isOpen={dispatchModal}
        title="Dispatch Responder"
        description="Dispatch a responder team to this incident"
        confirmText="Dispatch"
        showNotesField={true}
        loading={actionLoading}
        onConfirm={(notes) => handleDispatchAction(notes)}
        onClose={() => setDispatchModal(false)}
      />

      <ActionModal
        isOpen={evidenceModal}
        title="Request Evidence"
        description="Request evidence collection for this incident"
        confirmText="Request"
        showNotesField={true}
        loading={actionLoading}
        onConfirm={(notes) => handleRequestEvidenceAction(notes)}
        onClose={() => setEvidenceModal(false)}
      />

      <ActionModal
        isOpen={freezeModal}
        title="Freeze Incident"
        description="Freeze this incident pending further investigation"
        confirmText="Freeze"
        showNotesField={true}
        loading={actionLoading}
        danger={true}
        onConfirm={(notes) => handleFreezeAction(notes)}
        onClose={() => setFreezeModal(false)}
      />

      <ActionResultModal
        isOpen={resultModal.isOpen}
        success={resultModal.success}
        title={resultModal.title}
        message={resultModal.message}
        onClose={() => setResultModal({ ...resultModal, isOpen: false })}
      />

      {/* ✓ AC: Buttons for dispatch/evidence/freeze actions at bottom of detail panel */}
      {normalizedIncident && (
        <div className="px-4 pb-4 border-t border-border">
          <IncidentActionButtons
            status={normalizedIncident.status}
            onDispatch={() => setDispatchModal(true)}
            onRequestEvidence={() => setEvidenceModal(true)}
            onFreeze={() => setFreezeModal(true)}
            disabled={actionLoading}
          />
        </div>
      )}
    </div>
  )
})
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

export default IncidentDetail
