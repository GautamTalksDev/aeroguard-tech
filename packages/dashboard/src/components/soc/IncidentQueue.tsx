import React, { useMemo, useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Incident } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import { AlertTriangle, Clock, Sparkles, RefreshCw } from 'lucide-react'
import { cn } from '@/lib/utils'
import { toast } from 'sonner'

interface IncidentQueueProps {
  incidents: Incident[]
  selectedIncidentId?: string | null
  onSelectIncident: (incident: Incident) => void
  loading?: boolean
  newIncidentIds?: Set<string>
}

// Category extraction helper
const getCategory = (title: string, description?: string): string => {
  const text = `${title} ${description || ''}`.toLowerCase()
  if (text.includes('login') || text.includes('auth') || text.includes('credential')) return 'Authentication'
  if (text.includes('transaction') || text.includes('payment') || text.includes('transfer')) return 'Transaction'
  if (text.includes('network') || text.includes('traffic') || text.includes('ddos')) return 'Network'
  if (text.includes('malware') || text.includes('virus') || text.includes('infection')) return 'Malware'
  if (text.includes('phishing') || text.includes('email') || text.includes('spam')) return 'Phishing'
  if (text.includes('data') || text.includes('breach') || text.includes('leak')) return 'Data Security'
  return 'Security'
}

export default function IncidentQueue({
  incidents,
  selectedIncidentId,
  onSelectIncident,
  loading,
  newIncidentIds = new Set()
}: IncidentQueueProps) {
  const [searchParams, setSearchParams] = useSearchParams()
  const listRef = useRef<HTMLDivElement>(null)
  const itemRefs = useRef<Map<string, HTMLDivElement>>(new Map())
  const [focusedIndex, setFocusedIndex] = useState<number | null>(null)

  // Normalize and sort incidents by priority
  const sortedIncidents = useMemo(() => {
    const normalized = incidents.map(normalizeIncident)
    return [...normalized].sort(
      (a, b) => (b.priorityScore || 0) - (a.priorityScore || 0)
    )
  }, [incidents])

  // Keyboard navigation (j/k)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Only handle if queue is focused or no input is focused
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
        return
      }

      if (e.key === 'j' || e.key === 'k') {
        e.preventDefault()
        const currentIndex = focusedIndex !== null 
          ? focusedIndex 
          : sortedIncidents.findIndex(
              inc => inc.id === selectedIncidentId || inc.incident_id === selectedIncidentId
            )

        let newIndex: number
        if (e.key === 'j') {
          newIndex = currentIndex < sortedIncidents.length - 1 ? currentIndex + 1 : 0
        } else {
          newIndex = currentIndex > 0 ? currentIndex - 1 : sortedIncidents.length - 1
        }

        if (newIndex >= 0 && newIndex < sortedIncidents.length) {
          const incident = sortedIncidents[newIndex]
          setFocusedIndex(newIndex)
          handleSelect(incident)
          
          // Scroll into view
          const incidentId = incident.id || incident.incident_id
          const element = itemRefs.current.get(incidentId)
          if (element) {
            element.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
          }
        }
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [sortedIncidents, focusedIndex, selectedIncidentId])

  const handleSelect = (incident: Incident) => {
    const incidentId = incident.id || incident.incident_id
    onSelectIncident(incident)
    setSearchParams({ incidentId: incidentId || '' })
    
    // Focus management for accessibility
    const element = itemRefs.current.get(incidentId)
    if (element) {
      element.focus()
    }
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

  const getPriorityColor = (score: number) => {
    if (score >= 80) return 'bg-destructive'
    if (score >= 50) return 'bg-orange-500'
    return 'bg-success'
  }

  // Loading skeleton
  if (loading) {
    return (
      <div className="h-full flex flex-col bg-panel" role="status" aria-label="Loading incidents">
        <div className="px-4 py-3 border-b border-border">
          <div className="flex items-center justify-between">
            <Skeleton className="h-6 w-32" />
            <Skeleton className="h-5 w-12" />
          </div>
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {[1, 2, 3, 4, 5].map((i) => (
            <Card key={i} className="p-4">
              <div className="space-y-3">
                <div className="flex items-start justify-between">
                  <div className="flex-1 space-y-2">
                    <Skeleton className="h-4 w-3/4" />
                    <Skeleton className="h-3 w-full" />
                    <Skeleton className="h-3 w-2/3" />
                  </div>
                  <div className="flex flex-col gap-1">
                    <Skeleton className="h-5 w-16" />
                    <Skeleton className="h-5 w-20" />
                  </div>
                </div>
                <div className="flex items-center justify-between">
                  <Skeleton className="h-4 w-24" />
                  <Skeleton className="h-4 w-16" />
                </div>
                <div className="flex items-center justify-between">
                  <Skeleton className="h-4 w-20" />
                  <Skeleton className="h-4 w-16" />
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    )
  }

  // Empty state
  if (sortedIncidents.length === 0) {
    return (
      <div className="h-full flex flex-col bg-panel">
        <div className="px-4 py-3 border-b border-border">
          <h2 className="text-lg font-semibold text-foreground">Incident Queue</h2>
        </div>
        <div className="flex-1 flex items-center justify-center p-6">
          <div className="text-center max-w-sm">
            <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
              <AlertTriangle className="w-8 h-8 text-muted-foreground" />
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-2">No Incidents Found</h3>
            <p className="text-sm text-muted-foreground mb-4">
              There are no incidents in the queue. Incidents will appear here as they are detected.
            </p>
            <Button
              variant="outline"
              onClick={() => {
                toast.info('Refreshing incidents...')
                window.location.reload()
              }}
              className="gap-2"
            >
              <RefreshCw className="w-4 h-4" />
              Refresh
            </Button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col bg-panel" role="region" aria-label="Incident queue">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-foreground">Incident Queue</h2>
          <Badge variant="secondary" className="text-xs">
            {sortedIncidents.length}
          </Badge>
        </div>
      </div>

      {/* List */}
      <div 
        ref={listRef}
        className="flex-1 overflow-y-auto p-4 space-y-2"
        role="list"
        aria-label="Incident list"
      >
        {sortedIncidents.map((incident, index) => {
          const id = incident.id || incident.incident_id!
          const isSelected = selectedIncidentId === id
          const priorityScore = Math.round((incident.priorityScore || 0) * 100)
          const isNew = newIncidentIds.has(id)
          const category = getCategory(incident.title, incident.description)

          return (
            <TooltipProvider key={id}>
              <Tooltip>
                <TooltipTrigger asChild>
                  <Card
                    ref={el => {
                      if (el) itemRefs.current.set(id, el)
                    }}
                    tabIndex={isSelected ? 0 : -1}
                    role="listitem"
                    aria-label={`${incident.title}, ${incident.severity} severity, priority ${priorityScore}%`}
                    aria-selected={isSelected}
                    className={cn(
                      "p-4 cursor-pointer transition-all duration-200 hover:shadow-md relative",
                      "focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
                      isSelected && "ring-2 ring-primary border-primary shadow-md"
                    )}
                    onClick={() => handleSelect(incident)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault()
                        handleSelect(incident)
                      }
                    }}
                  >
                    {isNew && (
                      <span 
                        className="absolute top-2 right-2 text-primary animate-pulse"
                        aria-label="New incident"
                      >
                        <Sparkles className="w-4 h-4" />
                      </span>
                    )}
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex-1 min-w-0 pr-4">
                        <h3 className="text-sm font-semibold text-foreground truncate mb-1">
                          {incident.title}
                        </h3>
                        <p className="text-xs text-muted-foreground line-clamp-2">
                          {incident.description || incident.explanation || 'No description'}
                        </p>
                        <span className="inline-block mt-1 text-xs text-muted-foreground">
                          {category}
                        </span>
                      </div>
                      <div className="flex flex-col items-end gap-1 flex-shrink-0">
                        <Badge variant={getSeverityVariant(incident.severity)} className="text-xs capitalize">
                          {incident.severity}
                        </Badge>
                        <Badge variant={getStatusVariant(incident.status)} className="text-xs capitalize">
                          {incident.status}
                        </Badge>
                      </div>
                    </div>

                    <div className="flex items-center justify-between mt-3">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-medium text-muted-foreground">Priority:</span>
                        <div className="w-20 h-2 bg-muted rounded-full overflow-hidden">
                          <div
                            className={cn("h-full rounded-full transition-all duration-300", getPriorityColor(priorityScore))}
                            style={{ width: `${Math.min(priorityScore, 100)}%` }}
                            role="progressbar"
                            aria-valuenow={priorityScore}
                            aria-valuemin={0}
                            aria-valuemax={100}
                            aria-label={`Priority score: ${priorityScore}%`}
                          />
                        </div>
                        <span className="text-xs font-semibold text-foreground">
                          {priorityScore}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-xs text-muted-foreground">
                        <Clock className="w-3 h-3" aria-hidden="true" />
                        <span>{formatTime(incident.updatedAt || incident.updated_at || incident.createdAt || incident.created_at || new Date().toISOString())}</span>
                      </div>
                    </div>

                    <div className="mt-2 flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-medium text-muted-foreground">Confidence:</span>
                        <Badge variant="secondary" className="text-xs">
                          {Math.round((incident.confidence || 0) * 100)}%
                        </Badge>
                      </div>
                    </div>
                  </Card>
                </TooltipTrigger>
                <TooltipContent className="max-w-xs">
                  <p className="font-semibold mb-1">{incident.title}</p>
                  <p className="text-xs text-muted-foreground line-clamp-3">
                    {incident.explanation || incident.description || 'No detailed explanation available.'}
                  </p>
                  <p className="text-xs mt-2 text-right text-primary">Click to view details</p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          )
        })}
      </div>
    </div>
  )
}
