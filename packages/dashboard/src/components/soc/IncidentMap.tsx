import React, { useEffect, useRef, useMemo, useState } from 'react'
import L from 'leaflet'
import { Incident } from '@/types/soc'
import { normalizeIncident } from '@/utils/incidentNormalizer'
import { MapPin, AlertCircle, RefreshCw } from 'lucide-react'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { toast } from 'sonner'

// Fix Leaflet default icon issue
import icon from 'leaflet/dist/images/marker-icon.png'
import iconShadow from 'leaflet/dist/images/marker-shadow.png'

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
})

L.Marker.prototype.options.icon = DefaultIcon

interface IncidentMapProps {
  incidents: Incident[]
  selectedIncident?: Incident | null
  onSelectIncident?: (incident: Incident) => void
}

// Default center: Ottawa
const DEFAULT_CENTER: [number, number] = [45.4215, -75.6972]
const DEFAULT_ZOOM = 11
const MIN_HEIGHT = 360

// Create custom icon for markers
const createMarkerIcon = (color: string, isSelected: boolean = false) => {
  return L.divIcon({
    className: 'custom-marker',
    html: `
      <div style="
        width: ${isSelected ? '32px' : '24px'};
        height: ${isSelected ? '32px' : '24px'};
        background-color: ${color};
        border: 3px solid white;
        border-radius: 50% 50% 50% 0;
        transform: rotate(-45deg);
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        position: relative;
      ">
        <div style="
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%) rotate(45deg);
          width: ${isSelected ? '12px' : '8px'};
          height: ${isSelected ? '12px' : '8px'};
          background: white;
          border-radius: 50%;
        "></div>
      </div>
    `,
    iconSize: [isSelected ? 32 : 24, isSelected ? 32 : 24],
    iconAnchor: [isSelected ? 16 : 12, isSelected ? 16 : 12],
  })
}

const getPriorityColor = (score: number): string => {
  if (score >= 80) return '#ef4444' // Red for critical
  if (score >= 50) return '#f97316' // Orange for high
  return '#22c55e' // Green for medium/low
}

export default function IncidentMap({
  incidents,
  selectedIncident,
  onSelectIncident
}: IncidentMapProps) {
  const mapContainerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<L.Map | null>(null)
  const markersRef = useRef<L.Marker[]>([])
  const [isLoading, setIsLoading] = useState(true)

  // Normalize incidents
  const normalizedIncidents = useMemo(
    () => incidents.map(normalizeIncident),
    [incidents]
  )

  // Filter incidents with valid coordinates
  const incidentsWithCoords = useMemo(
    () => normalizedIncidents.filter(
      inc => inc.location && 
      typeof inc.location.lat === 'number' && 
      typeof inc.location.lng === 'number' &&
      !isNaN(inc.location.lat) &&
      !isNaN(inc.location.lng) &&
      inc.location.lat !== 0 &&
      inc.location.lng !== 0
    ),
    [normalizedIncidents]
  )

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return

    setIsLoading(true)
    
    // Small delay to ensure container is ready
    const timer = setTimeout(() => {
      if (!mapContainerRef.current) return

      // Create map
      const map = L.map(mapContainerRef.current, {
        center: DEFAULT_CENTER,
        zoom: DEFAULT_ZOOM,
        zoomControl: true,
        attributionControl: true
      })

      // Add OpenStreetMap tiles
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
      }).addTo(map)

      mapRef.current = map
      setIsLoading(false)
    }, 100)

    // Cleanup
    return () => {
      clearTimeout(timer)
      if (mapRef.current) {
        mapRef.current.remove()
        mapRef.current = null
      }
    }
  }, [])

  // Update markers when incidents change
  useEffect(() => {
    if (!mapRef.current) return

    // Clear existing markers
    markersRef.current.forEach(marker => {
      mapRef.current?.removeLayer(marker)
    })
    markersRef.current = []

    // Add markers for incidents with coordinates
    incidentsWithCoords.forEach(incident => {
      const lat = incident.location!.lat
      const lng = incident.location!.lng
      const isSelected = selectedIncident?.id === incident.id || 
                        selectedIncident?.incident_id === incident.incident_id
      const priorityScore = Math.round((incident.priorityScore || 0) * 100)
      const color = getPriorityColor(priorityScore)

      const marker = L.marker([lat, lng], {
        icon: createMarkerIcon(color, isSelected),
        zIndexOffset: isSelected ? 1000 : 0
      })

      // Add popup
      const popupContent = `
        <div style="min-width: 200px;">
          <h3 style="margin: 0 0 8px 0; font-size: 14px; font-weight: 600;">
            ${incident.title || 'Untitled Incident'}
          </h3>
          <p style="margin: 4px 0; font-size: 12px; color: #666;">
            Priority: <strong>${priorityScore}%</strong>
          </p>
          <p style="margin: 4px 0; font-size: 12px; color: #666;">
            Severity: <strong>${incident.severity}</strong>
          </p>
          ${incident.incident_id ? `<p style="margin: 4px 0; font-size: 11px; color: #999;">ID: ${incident.incident_id}</p>` : ''}
        </div>
      `
      marker.bindPopup(popupContent)

      // Handle click
      marker.on('click', () => {
        if (onSelectIncident) {
          onSelectIncident(incident)
          toast.info(`Selected: ${incident.title}`, {
            description: `Priority: ${priorityScore}% | Severity: ${incident.severity}`
          })
        }
      })

      marker.addTo(mapRef.current!)
      markersRef.current.push(marker)

      // If this is the selected incident, open its popup
      if (isSelected) {
        marker.openPopup()
      }
    })

    // Fit bounds to show all markers, or use default center if no markers
    if (incidentsWithCoords.length > 0) {
      const bounds = L.latLngBounds(
        incidentsWithCoords.map(inc => [inc.location!.lat, inc.location!.lng] as [number, number])
      )
      mapRef.current.fitBounds(bounds, { padding: [50, 50] })
    } else {
      mapRef.current.setView(DEFAULT_CENTER, DEFAULT_ZOOM)
    }
  }, [incidentsWithCoords, selectedIncident, onSelectIncident])

  // Update selected marker when selection changes
  useEffect(() => {
    if (!mapRef.current || !selectedIncident) return

    // Find and highlight selected marker
    markersRef.current.forEach((marker, idx) => {
      const incident = incidentsWithCoords[idx]
      if (!incident) return

      const isSelected = selectedIncident.id === incident.id || 
                        selectedIncident.incident_id === incident.incident_id

      if (isSelected) {
        const priorityScore = Math.round((incident.priorityScore || 0) * 100)
        const color = getPriorityColor(priorityScore)
        marker.setIcon(createMarkerIcon(color, true))
        marker.openPopup()
        
        // Pan to selected marker
        mapRef.current?.setView([incident.location!.lat, incident.location!.lng], 
          Math.max(mapRef.current.getZoom(), 13), { animate: true })
      } else {
        const priorityScore = Math.round((incident.priorityScore || 0) * 100)
        const color = getPriorityColor(priorityScore)
        marker.setIcon(createMarkerIcon(color, false))
      }
    })
  }, [selectedIncident, incidentsWithCoords])

  const hasValidCoords = incidentsWithCoords.length > 0

  return (
    <div className="h-full flex flex-col bg-panel border-r border-border">
      {/* Header */}
      <div className="px-4 py-3 border-b border-border bg-panel">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-foreground flex items-center gap-2">
            <MapPin className="w-4 h-4" />
            Incident Map
          </h2>
          <div className="text-sm text-muted-foreground">
            {hasValidCoords ? `${incidentsWithCoords.length} incidents` : 'No geo data'}
          </div>
        </div>
      </div>

      {/* Map Container */}
      <div 
        ref={mapContainerRef} 
        className="flex-1 min-h-[360px] w-full relative"
        style={{ minHeight: `${MIN_HEIGHT}px` }}
        role="region"
        aria-label="Incident map"
      >
        {/* Loading skeleton */}
        {isLoading && (
          <div className="absolute inset-0 bg-muted animate-pulse flex items-center justify-center z-[1000]">
            <div className="text-center">
              <Skeleton className="w-12 h-12 rounded-full mx-auto mb-3" />
              <Skeleton className="h-4 w-32 mx-auto" />
            </div>
          </div>
        )}

        {/* No geo data overlay */}
        {!isLoading && !hasValidCoords && (
          <div className="absolute inset-0 flex items-center justify-center bg-muted/50 z-[1000] pointer-events-none">
            <div className="bg-panel border border-border rounded-lg p-6 shadow-lg text-center max-w-sm mx-4 pointer-events-auto">
              <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
                <AlertCircle className="w-8 h-8 text-muted-foreground" />
              </div>
              <h3 className="text-base font-semibold text-foreground mb-2">No Geo Data</h3>
              <p className="text-sm text-muted-foreground mb-4">
                No incidents with valid coordinates available. Map shows default location (Ottawa).
              </p>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  toast.info('Refreshing map...')
                  window.location.reload()
                }}
                className="gap-2"
              >
                <RefreshCw className="w-4 h-4" />
                Refresh
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
