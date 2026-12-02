import React, { useState, useEffect, useRef, useCallback } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { useWebSocket } from '@/hooks/useWebSocket'
import { Incident } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { seedIncidents } from '@/data/seedIncidents'
import { fetchIncidents } from '@/lib/api'
import { cn } from '@/lib/utils'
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

const SEED_ENDPOINT = '/api/v1/seed/incidents'
const SEED_RETRY_DELAY = 1500
const SEED_DISMISS_DELAY = 1000
const NEW_INCIDENT_INDICATOR_DURATION = 30000
const FETCH_CONFIG = {
  limit: 100,
  sortBy: 'priority_score' as const,
  order: 'desc' as const
}

interface IncidentDetailHandle {
  addLogEntry: (logEntry: Record<string, unknown>) => void
}

interface WebSocketMessage {
  event_type: 'incident_created' | 'incident_updated' | string
  incident_id?: string
}

type ApiErrorState = 'offline' | 'empty' | null

export default function SOCDashboard() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [mode, setMode] = useState<'seed' | 'live'>('live')
  const [apiFallback, setApiFallback] = useState(false)
  const [apiErrorState, setApiErrorState] = useState<ApiErrorState>(null)
  const { isConnected, lastMessage, mode: wsMode, maxAttemptsReached } = useWebSocket()
  const [newIncidentIds, setNewIncidentIds] = useState<Set<string>>(new Set())
  const [hasTriedAutoSeed, setHasTriedAutoSeed] = useState(false)
  const incidentDetailRef = useRef<IncidentDetailHandle | null>(null)

  // Fetch incidents from API (Live Mode)
  const { data: apiData, isLoading: apiLoading, error: apiError, refetch } = useQuery({
    queryKey: ['incidents'],
    queryFn: async () => {
      try {
        const data = await fetchIncidents(FETCH_CONFIG)
        
        if (data?.incidents && data.incidents.length > 0) {
          setApiFallback(false)
          setApiErrorState(null)
          return data
        }

        // API returned empty list - attempt auto-seed once
        if (!hasTriedAutoSeed && mode === 'live') {
          setHasTriedAutoSeed(true)
          try {
            const seedResponse = await fetch(SEED_ENDPOINT, { method: 'POST' })
            if (seedResponse.ok) {
              await new Promise(resolve => setTimeout(resolve, SEED_RETRY_DELAY))
              const newData = await fetchIncidents(FETCH_CONFIG)
              if (newData?.incidents && newData.incidents.length > 0) {
                setApiFallback(false)
                setApiErrorState(null)
                return newData
              }
            }
          } catch {
            // Auto-seed failed, continue to fallback
          }
        }

        // Still empty after seeding attempt, use fallback
        setApiFallback(true)
        setApiErrorState('empty')
        return { incidents: seedIncidents }
      } catch (error) {
        // API failed, use fallback
        setApiFallback(true)
        setApiErrorState('offline')
        return { incidents: seedIncidents }
      }
    },
    enabled: mode === 'live',
    refetchInterval: false,
    throwOnError: false
  })

  // Reset auto-seed flag when switching modes
  useEffect(() => {
    setHasTriedAutoSeed(false)
    setApiFallback(false)
  }, [mode])

  // Handle WebSocket updates and track new incidents
  useEffect(() => {
    const wsMessage = lastMessage as WebSocketMessage | null
    if (!wsMessage) return

    const isIncidentEvent = wsMessage.event_type === 'incident_created' || wsMessage.event_type === 'incident_updated'
    if (!isIncidentEvent) return

    if (mode === 'live' && !apiFallback) {
      refetch()
    }

    // Track new incidents for "New" indicator
    if (wsMessage.event_type === 'incident_created' && wsMessage.incident_id) {
      setNewIncidentIds(prev => new Set(prev).add(wsMessage.incident_id!))
      
      const timeoutId = setTimeout(() => {
        setNewIncidentIds(prev => {
          const next = new Set(prev)
          next.delete(wsMessage.incident_id!)
          return next
        })
      }, NEW_INCIDENT_INDICATOR_DURATION)

      return () => clearTimeout(timeoutId)
    }
  }, [lastMessage, mode, apiFallback, refetch])

  // Determine which incidents to use and normalize them
  const rawIncidents = mode === 'seed' 
    ? seedIncidents 
    : (apiData?.incidents || (apiFallback ? seedIncidents : []))
  
  const incidents: Incident[] = rawIncidents.map(normalizeIncident)
  const loading = mode === 'live' ? apiLoading : false

  const handleSelectIncident = useCallback((incident: Incident) => {
    const incidentId = incident.id || incident.incident_id
    setSelectedIncident(incident)
    if (incidentId) {
      setSearchParams({ incidentId })
    }
  }, [setSearchParams])

  // Sync selected incident from URL on mount
  useEffect(() => {
    const urlIncidentId = searchParams.get('incidentId')
    if (!urlIncidentId || incidents.length === 0) return

    const incident = incidents.find(
      inc => (inc.id || inc.incident_id) === urlIncidentId
    )
    
    if (incident && (!selectedIncident || 
        (selectedIncident.id !== incident.id && 
         selectedIncident.incident_id !== incident.incident_id))) {
      setSelectedIncident(incident)
    }
  }, [searchParams, incidents, selectedIncident])

  const handleIncidentUpdate = useCallback((updated: Incident) => {
    if (selectedIncident && 
        (selectedIncident.id === updated.id || 
         selectedIncident.incident_id === updated.incident_id)) {
      setSelectedIncident(updated)
    }
    
    if (mode === 'live' && !apiFallback) {
      refetch()
    }
  }, [selectedIncident, mode, apiFallback, refetch])

  const handleTimelineUpdate = useCallback((logEntry: Record<string, unknown>) => {
    if (incidentDetailRef.current) {
      incidentDetailRef.current.addLogEntry(logEntry)
    }
  }, [])

  const handleSeedIncidents = useCallback(async () => {
    try {
      setHasTriedAutoSeed(false)
      const response = await fetch(SEED_ENDPOINT, { method: 'POST' })
      if (
