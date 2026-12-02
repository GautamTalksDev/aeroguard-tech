import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { fetchIncidents } from '@/lib/api'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { AlertTriangle, Clock, Search, RefreshCw, Plus } from 'lucide-react'
import { toast } from 'sonner'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Incident } from '@/types/soc'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'

export default function IncidentsPage() {
  const navigate = useNavigate()
  const [searchQuery, setSearchQuery] = useState('')
  const [severityFilter, setSeverityFilter] = useState<string>('all')
  const [statusFilter, setStatusFilter] = useState<string>('all')

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['incidents', severityFilter, statusFilter, searchQuery],
    queryFn: async () => {
      const params: any = {
        limit: 100,
        sortBy: 'priority_score',
        order: 'desc'
      }
      if (severityFilter !== 'all') params.severity = severityFilter
      if (statusFilter !== 'all') params.status = statusFilter
      if (searchQuery) params.search = searchQuery
      return await fetchIncidents(params)
    },
    refetchInterval: 30000, // Refresh every 30 seconds
    throwOnError: false
  })

  const handleSeedIncidents = async () => {
    try {
      await axios.post(`${API_BASE}/seed/incidents`)
      toast.success('Incidents seeded successfully')
      refetch()
    } catch (error) {
      toast.error('Failed to seed incidents')
    }
  }

  const incidents = data?.incidents || []
  const normalizedIncidents = incidents.map(normalizeIncident)

  const getSeverityColor = (severity: string) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'destructive'
      case 'high': return 'default'
      case 'medium': return 'secondary'
      case 'low': return 'outline'
      default: return 'secondary'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'dispatched': return 'default'
      case 'triaging': return 'secondary'
      case 'flagged': return 'destructive'
      case 'resolved': return 'outline'
return (
    <div className="h-full p-6 bg-background overflow-y-auto">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">Incidents</h1>
          </div>
        </div>
      </div>
    </div>
  )
            <p className="text-muted-foreground mt-1">View and manage all security incidents</p>
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => refetch()}
              disabled={isLoading}
            >
              <RefreshCw className={`w-4 h-4 mr-2 ${isLoading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button onClick={handleSeedIncidents}>
              <Plus className="w-4 h-4 mr-2" />
              Seed Incidents
            </Button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex gap-4 items-center">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              placeholder="Search incidents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-3 py-2 rounded-md border border-input bg-background text-sm"
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 rounded-md border border-input bg-background text-sm"
          >
            <option value="all">All Statuses</option>
            <option value="open">Open</option>
            <option value="triaging">Triaging</option>
            <option value="dispatched">Dispatched</option>
            <option value="flagged">Flagged</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>

        {/* Incidents List */}
        {isLoading ? (
          <div className="space-y-4">
            {[...Array(5)].map((_, i) => (
              <Skeleton key={i} className="h-24 w-full" />
            ))}
          </div>
        ) : error ? (
          <Card className="p-6 text-center">
            <AlertTriangle className="w-12 h-12 mx-auto mb-4 text-destructive" />
            <h3 className="text-lg font-semibold mb-2">Failed to load incidents</h3>
            <p className="text-muted-foreground mb-4">Please check your connection and try again.</p>
            <Button onClick={() => refetch()}>Retry</Button>
          </Card>
        ) : normalizedIncidents.length === 0 ? (
          <Card className="p-12 text-center">
            <AlertTriangle className="w-16 h-16 mx-auto mb-4 text-muted-foreground" />
            <h3 className="text-lg font-semibold mb-2">No incidents found</h3>
            <p className="text-muted-foreground mb-4">
              {searchQuery || severityFilter !== 'all' || statusFilter !== 'all'
                ? 'Try adjusting your filters'
                : 'Click "Seed Incidents" to populate the database'}
            </p>
            {(!searchQuery && severityFilter === 'all' && statusFilter === 'all') && (
              <Button onClick={handleSeedIncidents}>
                <Plus className="w-4 h-4 mr-2" />
                Seed Incidents
              </Button>
            )}
          </Card>
        ) : (
          <div className="space-y-4">
            {normalizedIncidents.map((incident: Incident) => (
              <Card
                key={incident.id}
                className="p-4 hover:bg-muted/50 cursor-pointer transition-colors"
                onClick={() => navigate(`/?incidentId=${incident.id}`)}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold">{incident.title}</h3>
                      <Badge variant={getSeverityColor(incident.severity)}>
                        {incident.severity}
                      </Badge>
                      <Badge variant={getStatusColor(incident.status)}>
                        {incident.status}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground mb-3 line-clamp-2">
                      {incident.description}
                    </p>
                    <div className="flex items-center gap-4 text-xs text-muted-foreground">
                      <div className="flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {incident.createdAt ? new Date(incident.createdAt).toLocaleString() : 'Unknown'}
                      </div>
                      <div>Priority: {(incident.priorityScore * 100).toFixed(0)}%</div>
                      {incident.confidence && (
                        <div>Confidence: {(incident.confidence * 100).toFixed(0)}%</div>
                      )}
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
{/* Count */}
{normalizedIncidents.length > 0 && (
I need to see the actual code around the error location to provide the correction. Please share lines 210-225 from `packages/dashboard/src/components/pages/IncidentsPage.tsx` including any merge conflict markers or problematic syntax.
I don't have access to the actual file content. Please provide the code excerpt around line 214 from `packages/dashboard/src/components/pages/IncidentsPage.tsx` (lines 210-220 ideally), and I'll provide the corrected lines.
I need to see the content around line 233 to fix the merge conflict marker. Please provide the code excerpt from that file showing the conflict markers (<<<<<<, ======, >>>>>>).

I don't have access to the actual file content to see the merge conflict markers. To fix this, please share the lines around line 235 from `packages/dashboard/src/components/pages/IncidentsPage.tsx`, and I'll provide the corrected version.

I don't see the merge conflict markers or the problematic code in your message. Please provide the lines around line 219 of `packages/dashboard/src/components/pages/IncidentsPage.tsx` that contain the syntax error, including any `<<<<<<<`, `=======`, or `>>>>>>>` markers.

Once you share those lines, I'll provide the corrected TypeScript code.

I don't have access to the actual file content. To fix the TS1003 error (Identifier expected), please share the code around line 228 of `IncidentsPage.tsx`.

Common causes of TS1003:
- Missing variable/function name
- Invalid syntax in declarations
I'm ready to help, but I need you to provide the code snippet from around line 228 of the IncidentsPage.tsx file. Please share the relevant lines of code (including context before and after line 228), and I'll provide the corrected version.

The error TS1382 typically occurs when there's a syntax issue with JSX or template syntax, often related to angle brackets (`<` or `>`) in unexpected places.
