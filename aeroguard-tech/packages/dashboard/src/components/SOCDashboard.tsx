import { useState, useEffect, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'
import IncidentCard from './IncidentCard'
import IncidentDetailDrawer, { Incident } from './IncidentDetailDrawer'
import { useWebSocket } from '../hooks/useWebSocket'
import { useSeedMode } from '../hooks/useSeedMode'
import './SOCDashboard.css'

const API_BASE = '/api/v1'
const REFETCH_INTERVAL_MS = 30000
const INCIDENTS_LIMIT = 100

interface WebSocketMessage {
  event_type: string
}

interface ApiIncidentsResponse {
  incidents: Incident[]
}

export default function SOCDashboard() {
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [seedMode, setSeedMode] = useState(false)
  const { isConnected, lastMessage } = useWebSocket()
  const { incidents: seedIncidents, loading: seedLoading } = useSeedMode(seedMode)

  // Fetch incidents from API
  const { data: apiData, isLoading: apiLoading, refetch } = useQuery({
    queryKey: ['incidents'],
    queryFn: async (): Promise<ApiIncidentsResponse> => {
      const response = await axios.get(
        `${API_BASE}/incidents?limit=${INCIDENTS_LIMIT}&sort_by=priority_score&order=desc`
      )
      return response.data
    },
    enabled: !seedMode,
    refetchInterval: REFETCH_INTERVAL_MS,
    retry: false
  })

  // Handle WebSocket updates
  useEffect(() => {
    if (lastMessage && !seedMode) {
      const wsMessage = lastMessage as WebSocketMessage
      if (wsMessage.event_type === 'incident_created' || wsMessage.event_type === 'incident_updated') {
        refetch()
      }
    }
  }, [lastMessage, seedMode, refetch])

  // Determine which incidents to use
  const incidents = seedMode ? seedIncidents : (apiData?.incidents || [])
  const loading = seedMode ? seedLoading : apiLoading

  // Sort incidents by priority_score
  const sortedIncidents = [...incidents].sort((a, b) => 
    (b.priority_score || 0) - (a.priority_score || 0)
  )

  const handleIncidentSelect = useCallback((incident: Incident) => {
    setSelectedIncident(incident)
  }, [])

  const handleDrawerClose = useCallback(() => {
    setSelectedIncident(null)
  }, [])

  const handleTriageComplete = useCallback(() => {
    if (!seedMode) {
      refetch()
    }
  }, [seedMode, refetch])

  const handleSeedModeChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    setSeedMode(e.target.checked)
  }, [])

  return (
    <div className="soc-dashboard">
      {/* Header */}
      <div className="soc-header">
        <div>
          <h1>🛡️ AeroGuard SOC Dashboard</h1>
          <p>Security Operations Center - Incident Triage & Analysis</p>
        </div>
        <div className="soc-header-controls">
          <div className="soc-header-status">
            <span className={`ws-status ${isConnected ? 'connected' : 'disconnected'}`}>
              {isConnected ? '●' : '○'} WebSocket: {isConnected ? 'Connected' : 'Disconnected'}
            </span>
            <label className="seed-mode-label">
              <input
                type="checkbox"
                checked={seedMode}
                onChange={handleSeedModeChange}
                aria-label="Toggle seed mode"
              />
              Seed Mode
            </label>
            <Link
              to="/internal/engine-console"
              className="engine-console-link"
            >
              🔧 Engine Console
            </Link>
          </div>
          <div className="incident-count">
            {loading ? 'Loading...' : `${sortedIncidents.length} incidents`}
          </div>
        </div>
      </div>

      {/* Main Layout */}
      <div className="soc-layout" style={{ marginRight: selectedIncident ? '450px' : '0' }}>
        {/* Left: Incident Feed */}
        <div className="soc-feed">
          <div className="soc-feed-header">
            <h2>Ranked Incident Feed</h2>
            <div className="soc-feed-subtitle">
              Sorted by Priority
            </div>
          </div>
          <div className="soc-feed-content">
            {loading ? (
              <div className="soc-feed-empty">
                Loading incidents...
              </div>
            ) : sortedIncidents.length === 0 ? (
              <div className="soc-feed-empty">
                {seedMode 
                  ? 'No incidents in seed data' 
                  : 'No incidents found. Try enabling Seed Mode or check API connection.'}
              </div>
            ) : (
              sortedIncidents.map((incident) => (
                <IncidentCard
                  key={incident.incident_id}
                  incident={incident}
                  onClick={() => handleIncidentSelect(incident)}
                  isSelected={selectedIncident?.incident_id === incident.incident_id}
                />
              ))
            )}
          </div>
        </div>

        {/* Center: Map Placeholder */}
        <div className="soc-map">
          <div className="soc-map-placeholder">
            <div className="soc-map-icon">
              🗺️
            </div>
            <h3>Map View</h3>
            <p>
              Map visualization coming soon
            </p>
            {selectedIncident && (
              <div className="soc-map-selected">
                <strong>Selected:</strong> {selectedIncident.incident_id}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Right: Detail Drawer (overlay) */}
      {selectedIncident && (
        <IncidentDetailDrawer
          incident={selectedIncident}
          onClose={handleDrawerClose}
          onTriageComplete={handleTriageComplete}
        />
      )}
    </div>
  )
}
**Key changes made:**

1. **Removed console.log**: Deleted the `console.log('Triage completed:', result)` call
2. **Type safety**: 
   - Added `WebSocketMessage` interface for type-safe WebSocket message handling
   - Added `ApiIncidentsResponse` interface for API response typing
   - Replaced implicit `any` types with explicit interfaces
3. **Extracted constants**: Moved magic numbers to named constants (`REFETCH_INTERVAL_MS`, `INCIDENTS_LIMIT`)
4. **Memoized callbacks**: Used `useCallback` for event handlers to prevent unnecessary re-renders
5. **Moved inline styles to CSS**: Converted inline styles to CSS classes (`.ws-status`, `.seed-mode-label`, `.engine-console-link`, `.incident-count`, `.soc-feed-subtitle`, `.soc-feed-empty`, `.soc-map-icon`, `.soc-map-selected`)
6. **Improved accessibility**: Added `aria-label` to checkbox input
7. **Better code organization**: Grouped related logic and improved readability
