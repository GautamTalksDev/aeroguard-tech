import React, { useState, useEffect, useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { useWebSocket } from '@/hooks/useWebSocket'
import { Incident } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { seedIncidents } from '@/data/seedIncidents'
import { fetchIncidents } from '@/lib/api'
<<<<<<< HEAD

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'
=======
import { cn } from '@/lib/utils'
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import { AlertTriangle, Clock, Activity, Shield, Info, Zap, FileText, RefreshCw } from 'lucide-react'
import { Button } from '@/components/ui/button'
import IncidentQueue from './IncidentQueue'
import IncidentDetail from './IncidentDetail'
import ExplainActionsPanel from './ExplainActionsPanel'
<<<<<<< HEAD
import MapView from '../map/MapView'
import { toast } from 'sonner'
import axios from 'axios'
import { cn } from '@/lib/utils'
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

export default function SOCDashboard() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [mode, setMode] = useState<'seed' | 'live'>('live')
  const [apiFallback, setApiFallback] = useState(false)
  const [apiErrorState, setApiErrorState] = useState<string | null>(null)
  const { isConnected, lastMessage, mode: wsMode, maxAttemptsReached } = useWebSocket()
  const [newIncidentIds, setNewIncidentIds] = useState<Set<string>>(new Set())

  // Auto-seed incidents when API is empty (only once)
  const [hasTriedAutoSeed, setHasTriedAutoSeed] = useState(false)

  // Fetch incidents from API (Live Mode)
  const { data: apiData, isLoading: apiLoading, error: apiError, refetch } = useQuery({
    queryKey: ['incidents'],
    queryFn: async () => {
      try {
        const data = await fetchIncidents({
          limit: 100,
          sortBy: 'priority_score',
          order: 'desc'
        })
        // Check if we got incidents back
        if (data && data.incidents && data.incidents.length > 0) {
          setApiFallback(false)
          setApiErrorState(null)
          return data
        } else {
          // API returned empty list - try to auto-seed once
          if (!hasTriedAutoSeed && mode === 'live') {
            setHasTriedAutoSeed(true)
            try {
<<<<<<< HEAD
              const seedResponse = await fetch(`${API_BASE}/seed/incidents`, { method: 'POST' })
              if (seedResponse.ok) {
                // Wait a moment for seeding to complete, then refetch
                await new Promise(resolve => setTimeout(resolve, 1000))
=======
              const seedResponse = await fetch('http://localhost:8000/api/v1/seed/incidents', { method: 'POST' })
              if (seedResponse.ok) {
                // Wait a moment for seeding to complete, then refetch
                await new Promise(resolve => setTimeout(resolve, 1500))
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                const newData = await fetchIncidents({
                  limit: 100,
                  sortBy: 'priority_score',
                  order: 'desc'
                })
                if (newData && newData.incidents && newData.incidents.length > 0) {
                  setApiFallback(false)
                  setApiErrorState(null)
                  return newData
                }
              }
            } catch (seedError) {
<<<<<<< HEAD
              // Silent error handling
=======
              console.warn('[DEBUG] Auto-seed request failed:', seedError)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            }
          }
          // Still empty after seeding attempt, use fallback
          setApiFallback(true)
          setApiErrorState('empty')
          return { incidents: seedIncidents }
        }
      } catch (error: any) {
        // API failed, use fallback
<<<<<<< HEAD
=======
        console.error('[DEBUG] fetchIncidents error:', error.message || error)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        setApiFallback(true)
        setApiErrorState('offline')
        return { incidents: seedIncidents }
      }
    },
    enabled: mode === 'live',
    refetchInterval: false, // Manual refresh only
    throwOnError: false
  })

  // Reset auto-seed flag when switching modes
  useEffect(() => {
    if (mode === 'seed') {
      setHasTriedAutoSeed(false)
      setApiFallback(false)
    } else if (mode === 'live') {
      setHasTriedAutoSeed(false)
    }
  }, [mode])

  // Handle WebSocket updates and track new incidents
  useEffect(() => {
    if (lastMessage && (lastMessage.event_type === 'incident_created' || lastMessage.event_type === 'incident_updated')) {
      if (mode === 'live' && !apiFallback) {
        refetch()
      }
<<<<<<< HEAD

=======
      
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
      // Track new incidents for "New" indicator
      if (lastMessage.event_type === 'incident_created' && lastMessage.incident_id) {
        setNewIncidentIds(prev => new Set(prev).add(lastMessage.incident_id!))
        // Remove "New" indicator after 30 seconds
        setTimeout(() => {
          setNewIncidentIds(prev => {
            const next = new Set(prev)
            next.delete(lastMessage.incident_id!)
            return next
          })
        }, 30000)
<<<<<<< HEAD
        
        // Play audio announcement if available
        if (lastMessage.audio && lastMessage.audio.url && lastMessage.audio.auto_play) {
          try {
            const audioUrl = lastMessage.audio.url.startsWith('http') 
              ? lastMessage.audio.url 
              : `${API_BASE.replace('/api/v1', '')}${lastMessage.audio.url}`
            
            const audio = new Audio(audioUrl)
            audio.volume = 0.7 // Set volume to 70%
            audio.play().catch(err => {
              console.warn('Failed to play audio announcement:', err)
            })
            
            // Show toast notification
            toast.success('New Incident', {
              description: lastMessage.audio.text || `Incident ${lastMessage.incident_id} created`,
              duration: 5000
            })
          } catch (error) {
            console.warn('Error playing audio announcement:', error)
          }
        }
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
      }
    }
  }, [lastMessage, mode, apiFallback, refetch])

  // Determine which incidents to use and normalize them
<<<<<<< HEAD
  const rawIncidents = mode === 'seed'
    ? seedIncidents
    : (apiData?.incidents || (apiFallback ? seedIncidents : []))

=======
  const rawIncidents = mode === 'seed' 
    ? seedIncidents 
    : (apiData?.incidents || (apiFallback ? seedIncidents : []))
  
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
  const incidents: Incident[] = rawIncidents.map(normalizeIncident)
  const loading = mode === 'live' ? apiLoading : false

  const handleSelectIncident = (incident: Incident) => {
    const incidentId = incident.id || incident.incident_id
    setSelectedIncident(incident)
    // Sync with URL
    if (incidentId) {
      setSearchParams({ incidentId })
    }
<<<<<<< HEAD
    // Toast notification for selection
    toast.info(`Selected: ${incident.title}`, {
      description: `Priority: ${Math.round((incident.priorityScore || 0) * 100)}% | Severity: ${incident.severity}`,
      duration: 2000
    })
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
  }

  // Sync selected incident from URL on mount
  useEffect(() => {
    const urlIncidentId = searchParams.get('incidentId')
    if (urlIncidentId && incidents.length > 0) {
      const incident = incidents.find(
        inc => (inc.id || inc.incident_id) === urlIncidentId
      )
      if (incident && (!selectedIncident || (selectedIncident.id !== incident.id && selectedIncident.incident_id !== incident.incident_id))) {
        setSelectedIncident(incident)
      }
    }
  }, [searchParams, incidents])

  const handleIncidentUpdate = (updated: Incident) => {
    // Update the selected incident if it's the same one
    if (selectedIncident && (selectedIncident.id === updated.id || selectedIncident.incident_id === updated.incident_id)) {
      setSelectedIncident(updated)
    }
    // Refetch to update the list
    if (mode === 'live' && !apiFallback) {
      refetch()
    }
  }

  const incidentDetailRef = useRef<{ addLogEntry: (logEntry: any) => void } | null>(null)

  const handleTimelineUpdate = (logEntry: any) => {
    // Update timeline in IncidentDetail panel
    if (incidentDetailRef.current) {
      incidentDetailRef.current.addLogEntry(logEntry)
    }
  }

  return (
    <div className="w-full h-full flex flex-col bg-background">
      {/* Fallback Banner */}
      {apiFallback && mode === 'live' && (
        <div className="bg-gradient-to-r from-orange-500 to-orange-700 text-white px-6 py-3 flex items-center justify-between text-sm font-semibold shadow-md z-50">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            <span>
              {apiErrorState === 'offline'
<<<<<<< HEAD
                ? 'API offline — using seeded incidents'
=======
                ? 'API offline — using seeded incidents' 
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                : 'API returned no incidents — click "Seed Incidents" to populate'}
            </span>
          </div>
          <div className="flex gap-2 items-center">
            <button
              onClick={async () => {
                try {
                  setHasTriedAutoSeed(false)
<<<<<<< HEAD
                  const response = await fetch(`${API_BASE}/seed/incidents`, { method: 'POST' })
=======
                  const response = await fetch('/api/v1/seed/incidents', { method: 'POST' })
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                  if (response.ok) {
                    await new Promise(resolve => setTimeout(resolve, 1000))
                    await refetch()
                    setApiFallback(false)
                  }
                } catch (error) {
                  // Silent error handling
                }
              }}
              className="bg-white/25 border border-white/40 text-white px-3 py-1.5 rounded-md text-sm font-semibold transition-all hover:bg-white/30"
            >
              🌱 Seed Incidents
            </button>
            <button
              onClick={async () => {
                setApiFallback(false)
                if (mode === 'live') {
                  try {
                    await refetch()
                  } catch (error) {
                    // Silent error handling
                  }
                }
              }}
              className="bg-white/25 border border-white/40 text-white px-3 py-1.5 rounded-md text-sm font-semibold transition-all hover:bg-white/30"
            >
              Dismiss
            </button>
          </div>
        </div>
      )}

      {/* WebSocket Max Attempts Banner */}
      {maxAttemptsReached && (
        <div className="bg-destructive text-destructive-foreground px-6 py-3 flex items-center justify-between text-sm font-semibold shadow-md z-50">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            <span>WebSocket connection failed after 5 attempts. Real-time updates disabled.</span>
          </div>
<<<<<<< HEAD
          <button
=======
            <button
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            onClick={() => window.location.reload()}
            className="bg-white/25 border border-white/40 text-white px-3 py-1.5 rounded-md text-sm font-semibold transition-all hover:bg-white/30"
          >
            Reload Page
<<<<<<< HEAD
          </button>
        </div>
=======
            </button>
          </div>
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
      )}

      {/* Manual Refresh Button */}
      <div className="px-4 py-2 border-b border-border bg-panel flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">Incidents</span>
          <Badge variant="secondary" className="text-xs">
            {incidents.length}
          </Badge>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={async () => {
<<<<<<< HEAD
            toast.info('Refreshing incidents...', { duration: 1500 })
            await refetch()
            toast.success('Incidents refreshed', { duration: 2000 })
=======
            await refetch()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
          }}
          disabled={apiLoading}
          className="gap-2"
          aria-label="Refresh incidents list"
        >
          <RefreshCw className={cn("w-4 h-4", apiLoading && "animate-spin")} />
          Refresh
        </Button>
      </div>

<<<<<<< HEAD

      {/* Tabs for Queue and Map Views */}
      <Tabs defaultValue="queue" className="flex-1 flex flex-col overflow-hidden">
        <TabsList className="mx-4 mt-2 w-fit">
          <TabsTrigger value="queue">Queue View</TabsTrigger>
          <TabsTrigger value="map">Map View</TabsTrigger>
        </TabsList>

        <TabsContent value="queue" className="flex-1 flex flex-col lg:grid lg:grid-cols-[minmax(280px,360px)_1fr_minmax(280px,360px)] gap-0 overflow-hidden mt-0">
          {/* Panel 1: Incident Queue */}
          <div className="border-r border-border overflow-hidden flex flex-col">
            <IncidentQueue
              incidents={incidents}
              selectedIncidentId={selectedIncident?.id || selectedIncident?.incident_id || null}
              onSelectIncident={handleSelectIncident}
              loading={loading}
              newIncidentIds={newIncidentIds}
            />
          </div>

          {/* Panel 2: Incident Detail */}
          <div className="border-r border-border overflow-hidden flex flex-col">
            <IncidentDetail
              ref={incidentDetailRef}
              incident={selectedIncident}
              onIncidentUpdate={handleIncidentUpdate}
              useLiveAPI={mode === 'live' && !apiFallback}
              loading={loading}
              onTimelineUpdate={handleTimelineUpdate}
            />
          </div>

          {/* Panel 3: Explain + Actions */}
          <div className="overflow-hidden flex flex-col">
            <ExplainActionsPanel
              incident={selectedIncident}
              useLiveAPI={mode === 'live' && !apiFallback}
              loading={loading}
              onTimelineUpdate={handleTimelineUpdate}
            />
          </div>
        </TabsContent>

        <TabsContent value="map" className="flex-1 overflow-hidden mt-0">
          <MapView
            incidents={incidents.map(inc => ({
              incident_id: inc.id || inc.incident_id,
              title: inc.title,
              severity: inc.severity,
              status: inc.status,
              priority_score: inc.priorityScore,
              location: inc.location ? {
                latitude: inc.location.lat || inc.location.latitude,
                longitude: inc.location.lng || inc.location.longitude
              } : undefined
            }))}
            onIncidentClick={handleSelectIncident}
            onCreateIncident={async (lat, lng) => {
              try {
                toast.info('Creating incident at selected location...')
                const response = await axios.post('/api/v1/incidents', {
                  title: `New Incident at ${lat.toFixed(4)}, ${lng.toFixed(4)}`,
                  description: 'Incident created from map',
                  type: 'manual',
                  source: 'map_tool',
                  severity: 'medium',
                  status: 'new',
                  location: {
                    latitude: lat,
                    longitude: lng
                  }
                })
                toast.success('Incident created successfully')
                await refetch()
              } catch (error: any) {
                toast.error(`Failed to create incident: ${error.message}`)
              }
            }}
          />
        </TabsContent>
      </Tabs>
=======
      {/* Three Panel Layout - Responsive */}
      <div className="flex-1 flex flex-col lg:grid lg:grid-cols-[minmax(280px,360px)_1fr_minmax(280px,360px)] gap-0 overflow-hidden">
        {/* Panel 1: Incident Queue */}
        <div className="border-r border-border overflow-hidden flex flex-col">
          <IncidentQueue
          incidents={incidents}
            selectedIncidentId={selectedIncident?.id || selectedIncident?.incident_id || null}
            onSelectIncident={handleSelectIncident}
          loading={loading}
            newIncidentIds={newIncidentIds}
          />
        </div>

        {/* Panel 2: Incident Detail */}
        <div className="border-r border-border overflow-hidden flex flex-col">
          <IncidentDetail
            ref={incidentDetailRef}
          incident={selectedIncident}
            onIncidentUpdate={handleIncidentUpdate}
          useLiveAPI={mode === 'live' && !apiFallback}
            loading={loading}
            onTimelineUpdate={handleTimelineUpdate}
        />
      </div>

        {/* Panel 3: Explain + Actions */}
        <div className="overflow-hidden flex flex-col">
          <ExplainActionsPanel
            incident={selectedIncident}
            useLiveAPI={mode === 'live' && !apiFallback}
            loading={loading}
            onTimelineUpdate={handleTimelineUpdate}
          />
        </div>
      </div>
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    </div>
  )
}
