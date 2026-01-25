import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'
import IncidentCard from './IncidentCard'
import IncidentDetailDrawer, { Incident } from './IncidentDetailDrawer'
import { useWebSocket } from '../hooks/useWebSocket'
import { useSeedMode } from '../hooks/useSeedMode'
import './SOCDashboard.css'

const API_BASE = '/api/v1'

export default function SOCDashboard() {
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [seedMode, setSeedMode] = useState(false)
  const { isConnected, lastMessage } = useWebSocket()
  const { incidents: seedIncidents, loading: seedLoading } = useSeedMode(seedMode)

  // Fetch incidents from API
  const { data: apiData, isLoading: apiLoading, refetch } = useQuery({
    queryKey: ['incidents'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE}/incidents?limit=100&sort_by=priority_score&order=desc`)
      return response.data
    },
    enabled: !seedMode,
    refetchInterval: 30000, // Refetch every 30 seconds
    retry: false
  })

  // Handle WebSocket updates
  useEffect(() => {
    if (lastMessage && (lastMessage.event_type === 'incident_created' || lastMessage.event_type === 'incident_updated')) {
      if (!seedMode) {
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

  return (
    <div className="soc-dashboard">
      {/* Header */}
      <div className="soc-header">
        <div>
          <h1>🛡️ AeroGuard SOC Dashboard</h1>
          <p>Security Operations Center - Incident Triage & Analysis</p>
        </div>
        <div className="soc-header-controls">
          <div style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '1rem',
            marginRight: '1rem'
          }}>
            <span style={{ 
              color: isConnected ? '#4CAF50' : '#f44336',
              fontSize: '0.9rem'
            }}>
              {isConnected ? '●' : '○'} WebSocket: {isConnected ? 'Connected' : 'Disconnected'}
            </span>
            <label style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.5rem',
              fontSize: '0.9rem',
              cursor: 'pointer'
            }}>
              <input
                type="checkbox"
                checked={seedMode}
                onChange={(e) => setSeedMode(e.target.checked)}
              />
              Seed Mode
            </label>
            <Link
              to="/internal/engine-console"
              style={{
                color: 'white',
                textDecoration: 'none',
                fontSize: '0.9rem',
                padding: '0.5rem 1rem',
                background: 'rgba(255, 255, 255, 0.2)',
                borderRadius: '4px',
                transition: 'background 0.2s'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = 'rgba(255, 255, 255, 0.3)'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = 'rgba(255, 255, 255, 0.2)'
              }}
            >
              🔧 Engine Console
            </Link>
          </div>
          <div style={{ fontSize: '0.9rem', color: 'rgba(255,255,255,0.9)' }}>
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
            <div style={{ fontSize: '0.85rem', color: '#666' }}>
              Sorted by Priority
            </div>
          </div>
          <div className="soc-feed-content">
            {loading ? (
              <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
                Loading incidents...
              </div>
            ) : sortedIncidents.length === 0 ? (
              <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>
                {seedMode 
                  ? 'No incidents in seed data' 
                  : 'No incidents found. Try enabling Seed Mode or check API connection.'}
              </div>
            ) : (
              sortedIncidents.map((incident) => (
                <IncidentCard
                  key={incident.incident_id}
                  incident={incident}
                  onClick={() => setSelectedIncident(incident)}
                  isSelected={selectedIncident?.incident_id === incident.incident_id}
                />
              ))
            )}
          </div>
        </div>

        {/* Center: Map Placeholder */}
        <div className="soc-map">
          <div className="soc-map-placeholder">
            <div style={{ 
              fontSize: '3rem', 
              marginBottom: '1rem',
              opacity: 0.3
            }}>
              🗺️
            </div>
            <h3 style={{ color: '#999', margin: 0 }}>Map View</h3>
            <p style={{ color: '#999', fontSize: '0.9rem', marginTop: '0.5rem' }}>
              Map visualization coming soon
            </p>
            {selectedIncident && (
              <div style={{
                marginTop: '2rem',
                padding: '1rem',
                background: '#f5f5f5',
                borderRadius: '6px',
                fontSize: '0.85rem'
              }}>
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
          onClose={() => setSelectedIncident(null)}
          onTriageComplete={(result) => {
            console.log('Triage completed:', result)
            // Optionally refresh incidents
            if (!seedMode) {
              refetch()
            }
          }}
        />
      )}
    </div>
  )
}

