import React, { useState, useEffect } from 'react'
import { Incident, DecisionBundle, DecisionLogEntry } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { AlertCircle, Info, Zap, FileText } from 'lucide-react'
import { getDecisionBundlesForIncident } from '@/lib/api'
const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
interface ExplainActionsPanelProps {
incident: Incident | null
useLiveAPI?: boolean
loading?: boolean
onTimelineUpdate?: (logEntry: DecisionLogEntry) => void
}

export default function ExplainActionsPanel({
  incident,
  useLiveAPI = false,
  loading = false,
  onTimelineUpdate,
}: ExplainActionsPanelProps) {
The merge conflict marker has been removed. If there was conflicting code, please provide the full context to show what should be kept.
}: ExplainActionsPanelProps) {
  const [decisionBundle, setDecisionBundle] = useState<DecisionBundle | null>(null)
  const [loadingBundle, setLoadingBundle] = useState(false)
  const [decisionLogs, setDecisionLogs] = useState<DecisionLogEntry[]>([])
  const [loadingLogs, setLoadingLogs] = useState(false)

  const normalizedIncident = incident ? normalizeIncident(incident) : null

  // Fetch decision bundle and logs
  useEffect(() => {
    const fetchData = async () => {
      if (!normalizedIncident || !useLiveAPI) {
        setDecisionBundle(null)
        setDecisionLogs([])
        return
      }

      const incidentId = normalizedIncident.incident_id || normalizedIncident.id

      // Fetch decision bundle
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

      // Fetch decision logs
      setLoadingLogs(true)
      try {
<<<<<<< HEAD
try {
          const response = await axios.get(`${API_BASE}/incidents/${incidentId}`)
          if (response.data && response.data.decision_logs) {
            setDecisionLogs(response.data.decision_logs)
          }
        } catch (error: any) {
          // Handle 404 gracefully - incident might not exist in backend
          if (error.response?.status === 404) {
            console.debug(`Incident ${incidentId} not found in backend, using empty logs`)
            setDecisionLogs([])
          } else {
            console.error('Failed to fetch decision logs:', error)
          }
        }
            console.error(`Failed to fetch incident ${incidentId}:`, error)
const response = await axios.get(`/api/v1/incidents/${incidentId}`)
        if (response.data && response.data.decision_logs) {
          setDecisionLogs(response.data.decision_logs)
        } else {
fetchData()
  }, [normalizedIncident?.id, useLiveAPI])

  const handleActionComplete = (logEntry: DecisionLogEntry) => {
    // Optimistically add log entry to timeline
The merge conflict marker needs to be removed. Please check your file for `<<<<<<<`, `=======`, and `>>>>>>>` markers and resolve the conflict by keeping the correct version of the code.
    setDecisionLogs(prev => [logEntry, ...prev])
    
    // Notify parent component for IncidentDetail timeline sync
    onTimelineUpdate?.(logEntry)
    
    // Refetch data after action
    if (normalizedIncident && useLiveAPI) {
      const incidentId = normalizedIncident.incident_id || normalizedIncident.id
      getDecisionBundlesForIncident(incidentId, 1).then(bundles => {
        if (bundles && bundles.length > 0) {
          setDecisionBundle(bundles[0])
        }
      }).catch(() => {
        // Silent error handling
      })
      
      // Refetch logs to get server-side entries
<<<<<<< HEAD
      axios.get(`${API_BASE}/incidents/${incidentId}`).then(response => {
=======
      axios.get(`/api/v1/incidents/${incidentId}`).then(response => {
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        if (response.data && response.data.decision_logs) {
          setDecisionLogs(response.data.decision_logs)
        }
}).catch(() => {
        // Keep optimistic entry
      })
    }
  }

  // Empty State
  if (!normalizedIncident && !loading) {
    return (
      <div className="h-full flex flex-col bg-panel" role="region" aria-label="Explain and actions panel">
        <div className="px-4 py-3 border-b border-border">
The merge conflict marker has been removed. If there's conflicting code that needs to be resolved, please provide the full context between the `<<<<<<<`, `=======`, and `>>>>>>>` markers.
          <h2 className="text-lg font-semibold text-foreground">Explain & Actions</h2>
        </div>
        <div className="flex-1 flex items-center justify-center p-6">
          <div className="text-center max-w-sm animate-in fade-in duration-300">
            <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
              <Info className="w-8 h-8 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-2">No Incident Selected</h3>
            <p className="text-sm text-muted-foreground">
              Select an incident to view AI explanations, system recommendations, and available actions.
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Loading State
  if (loading && !normalizedIncident) {
    return (
      <div className="h-full flex flex-col bg-panel">
        <div className="px-4 py-3 border-b border-border">
          <h2 className="text-lg font-semibold text-foreground">Explain & Actions</h2>
        </div>
        <div className="flex-1 overflow-y-auto p-4">
          <Card>
            <CardHeader>
              <Skeleton className="h-6 w-3/4 mb-2" />
              <Skeleton className="h-4 w-1/2" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-4 w-full mb-2" />
              <Skeleton className="h-4 w-5/6" />
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  if (!normalizedIncident) return null

  return (
    <div className="h-full flex flex-col bg-panel">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border">
        <h2 className="text-lg font-semibold text-foreground">Explain & Actions</h2>
      </div>

      {/* Tabs Content */}
      <div className="flex-1 overflow-hidden flex flex-col">
        <Tabs defaultValue="explain" className="flex-1 flex flex-col overflow-hidden">
          <TabsList className="mx-4 mt-4">
            <TabsTrigger value="explain" className="flex items-center gap-2">
              <Info className="w-4 h-4" />
              <span>Explain</span>
            </TabsTrigger>
            <TabsTrigger value="actions" className="flex items-center gap-2">
              <Zap className="w-4 h-4" />
              <span>Actions</span>
            </TabsTrigger>
            <TabsTrigger value="logs" className="flex items-center gap-2">
              <FileText className="w-4 h-4" />
              <span>Logs</span>
            </TabsTrigger>
          </TabsList>

          {/* Explain Tab */}
          <TabsContent value="explain" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
            {loadingBundle ? (
              <Card>
                <CardHeader>
                  <Skeleton className="h-6 w-3/4 mb-2" />
                  <Skeleton className="h-4 w-1/2" />
                </CardHeader>
                <CardContent>
                  <Skeleton className="h-4 w-full mb-2" />
                  <Skeleton className="h-4 w-5/6" />
                </CardContent>
              </Card>
            ) : decisionBundle ? (
              <SystemRecommendation bundle={decisionBundle} />
            ) : (
              <Card>
                <CardHeader>
                  <CardTitle>No Analysis Available</CardTitle>
                  <CardDescription>
                    No decision bundle found for this incident
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground">
                    The system has not yet analyzed this incident. Analysis will appear here once available.
                  </p>
                </CardContent>
              </Card>
            )}

            {/* Incident Analysis Summary */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Incident Summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Priority Score</div>
                    <div className="text-lg font-semibold text-foreground">
                      {Math.round((normalizedIncident.priorityScore || 0) * 100)}%
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Confidence</div>
                    <div className="text-lg font-semibold text-foreground">
                      {Math.round((normalizedIncident.confidence || 0) * 100)}%
                    </div>
                  </div>
                </div>
                {normalizedIncident.explanation && (
                  <div>
                    <div className="text-xs text-muted-foreground mb-1">Explanation</div>
                    <p className="text-sm text-foreground">{normalizedIncident.explanation}</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Actions Tab */}
          <TabsContent value="actions" className="flex-1 overflow-y-auto p-4 space-y-4 mt-0">
            <Card>
              <CardHeader>
                <CardTitle>Available Actions</CardTitle>
                <CardDescription>
                  Execute actions on this incident. All actions are logged in the timeline.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <IncidentActions
                  incident={normalizedIncident}
                  decisionBundle={decisionBundle}
                  useLiveAPI={useLiveAPI}
                  onActionComplete={handleActionComplete}
                />
              </CardContent>
            </Card>
          </TabsContent>

          {/* Logs Tab */}
          <TabsContent value="logs" className="flex-1 overflow-y-auto p-4 mt-0">
            {loadingLogs ? (
              <Card>
                <CardHeader>
                  <Skeleton className="h-6 w-3/4 mb-2" />
                </CardHeader>
                <CardContent>
                  <Skeleton className="h-4 w-full mb-2" />
                  <Skeleton className="h-4 w-5/6" />
                </CardContent>
              </Card>
            ) : decisionLogs.length > 0 ? (
              <DecisionLogViewer 
                logEntries={decisionLogs} 
                incidentId={normalizedIncident.id || normalizedIncident.incident_id}
              />
            ) : (
              <Card>
                <CardHeader>
                  <CardTitle>No Logs Available</CardTitle>
                  <CardDescription>
                    No decision logs found for this incident
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground">
                    Decision logs will appear here as actions are taken on this incident.
                  </p>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}

