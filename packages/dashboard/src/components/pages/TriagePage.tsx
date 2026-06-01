import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { fetchIncidents } from '@/lib/api'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { AlertTriangle, Activity, Zap, CheckCircle2, XCircle, Loader2 } from 'lucide-react'
import { toast } from 'sonner'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Incident } from '@/types/soc'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'

export default function TriagePage() {
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [triageAction, setTriageAction] = useState<'investigate' | 'ignore' | 'escalate' | null>(null)

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['incidents', 'triage'],
    queryFn: async () => {
      return await fetchIncidents({
        limit: 50,
        sortBy: 'priority_score',
        order: 'desc',
        status: 'open'
      })
    },
    refetchInterval: 10000, // Refresh every 10 seconds for triage
    throwOnError: false
  })

  const incidents = data?.incidents || []
  const normalizedIncidents = incidents.map(normalizeIncident)
  const pendingIncidents = normalizedIncidents.filter(inc => 
    inc.status === 'open' || inc.status === 'triaging'
  )

  const handleTriageAction = async (incidentId: string, action: string) => {
    try {
      setTriageAction(action as any)
      // For now, just update the incident status
      // The triage endpoint expects a different format
      if (action === 'investigate') {
        await axios.post(`${API_BASE}/incidents/${incidentId}/actions/request-evidence`)
        toast.success('Investigation started - evidence requested')
      } else if (action === 'escalate') {
        await axios.post(`${API_BASE}/incidents/${incidentId}/actions/dispatch`)
        toast.success('Incident escalated - responder dispatched')
      }
      refetch()
      setSelectedIncident(null)
    } catch (error: any) {
      toast.error(`Failed to ${action} incident: ${error.message}`)
    } finally {
      setTriageAction(null)
    }
  }

  const handleRequestEvidence = async (incidentId: string) => {
    try {
      await axios.post(`${API_BASE}/incidents/${incidentId}/actions/request-evidence`)
      toast.success('Evidence requested')
      refetch()
    } catch (error: any) {
      toast.error(`Failed to request evidence: ${error.message}`)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'destructive'
      case 'high': return 'default'
      case 'medium': return 'secondary'
      case 'low': return 'outline'
      default: return 'secondary'
    }
  }

  return (
    <div className="h-full p-6 bg-background overflow-y-auto">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold flex items-center gap-2">
              <Activity className="w-8 h-8" />
              Triage
            </h1>
            <p className="text-muted-foreground mt-1">
              Review and prioritize security incidents requiring attention
            </p>
          </div>
          <Badge variant="secondary" className="text-sm">
            {pendingIncidents.length} Pending
          </Badge>
        </div>

        {/* Triage Queue */}
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[...Array(6)].map((_, i) => (
              <Skeleton key={i} className="h-64" />
            ))}
          </div>
        ) : error ? (
          <Card className="p-6 text-center">
            <AlertTriangle className="w-12 h-12 mx-auto mb-4 text-destructive" />
            <h3 className="text-lg font-semibold mb-2">Failed to load incidents</h3>
            <p className="text-muted-foreground mb-4">Please check your connection and try again.</p>
            <Button onClick={() => refetch()}>Retry</Button>
          </Card>
        ) : pendingIncidents.length === 0 ? (
          <Card className="p-12 text-center">
            <CheckCircle2 className="w-16 h-16 mx-auto mb-4 text-success" />
            <h3 className="text-lg font-semibold mb-2">All Clear!</h3>
            <p className="text-muted-foreground">
              No incidents pending triage at this time.
            </p>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {pendingIncidents.map((incident: Incident) => (
              <Card
                key={incident.id}
                className={`cursor-pointer transition-all hover:shadow-lg ${
                  selectedIncident?.id === incident.id ? 'ring-2 ring-primary' : ''
                }`}
                onClick={() => setSelectedIncident(incident)}
              >
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <CardTitle className="text-base line-clamp-2">{incident.title}</CardTitle>
                    <Badge variant={getSeverityColor(incident.severity)}>
                      {incident.severity}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <p className="text-sm text-muted-foreground line-clamp-3">
                    {incident.description}
                  </p>
                  
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <div>Priority: {(incident.priorityScore * 100).toFixed(0)}%</div>
                    {incident.confidence && (
                      <div>Confidence: {(incident.confidence * 100).toFixed(0)}%</div>
                    )}
                  </div>

                  {selectedIncident?.id === incident.id && (
                    <div className="pt-4 border-t space-y-2">
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          variant="default"
                          className="flex-1"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleTriageAction(incident.id, 'investigate')
                          }}
                          disabled={triageAction === 'investigate'}
                        >
                          {triageAction === 'investigate' ? (
                            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                          ) : (
                            <Zap className="w-4 h-4 mr-2" />
                          )}
                          Investigate
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          className="flex-1"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleTriageAction(incident.id, 'escalate')
                          }}
                          disabled={triageAction === 'escalate'}
                        >
                          {triageAction === 'escalate' ? (
                            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                          ) : (
                            <AlertTriangle className="w-4 h-4 mr-2" />
                          )}
                          Escalate
                        </Button>
                      </div>
                      <Button
                        size="sm"
                        variant="ghost"
                        className="w-full"
                        onClick={(e) => {
                          e.stopPropagation()
                          handleRequestEvidence(incident.id)
                        }}
                      >
                        Request Evidence
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>
        )}
export default function TriagePage() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold mb-4">Triage</h1>
      <p className="text-muted-foreground">Triage page - Coming soon</p>
    </div>
  )
}
  )
}
// Remove the merge conflict marker line entirely
// Line 225 should be deleted if it only contains: >>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
If there's actual conflicting code around line 225, provide the full context and I can give you the corrected lines. The error indicates a git merge conflict marker that needs to be resolved by choosing which version of the code to keep.
