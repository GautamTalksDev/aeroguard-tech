import React, { useState, useRef, useEffect } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMapEvents, useMap } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { MapPin, Plus, Layers } from 'lucide-react'
import { cn } from '@/lib/utils'

// Fix Leaflet default icon issue with webpack
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
})

// Ottawa bounds
const OTTAWA_CENTER: [number, number] = [45.4215, -75.6972]
const OTTAWA_BOUNDS: [[number, number], [number, number]] = [
    [45.25, -76.35], // Southwest
    [45.53, -75.45]  // Northeast
]

// Custom icons
const createIncidentIcon = (severity: string) => {
    const colors: Record<string, string> = {
        critical: '#ef4444',
        high: '#f97316',
        medium: '#eab308',
        low: '#22c55e'
    }

    const color = colors[severity] || colors.medium

    return L.divIcon({
        className: 'custom-incident-marker',
        html: `<div style="
      background: ${color};
      width: 24px;
      height: 24px;
      border-radius: 50%;
      border: 3px solid white;
      box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    "></div>`,
        iconSize: [24, 24],
        iconAnchor: [12, 12]
    })
}

interface Incident {
    incident_id?: string
    _id?: string
    title: string
    severity: string
    status: string
    location?: {
        latitude: number
        longitude: number
    }
    priority_score?: number
}

interface MapViewProps {
    incidents: Incident[]
    onIncidentClick?: (incident: Incident) => void
    onCreateIncident?: (lat: number, lng: number) => void
    showLayers?: boolean
}

// Component to handle map bounds
function MapBounds() {
    const map = useMap()

    useEffect(() => {
        map.setMaxBounds(OTTAWA_BOUNDS)
        map.on('drag', () => {
            map.panInsideBounds(OTTAWA_BOUNDS, { animate: false })
        })
    }, [map])

    return null
}

// Component for drawing mode
function DrawingTool({ onPlaceMarker, enabled }: { onPlaceMarker: (lat: number, lng: number) => void, enabled: boolean }) {
    useMapEvents({
        click(e: L.LeafletMouseEvent) {
            if (enabled) {
                onPlaceMarker(e.latlng.lat, e.latlng.lng)
            }
        }
    })
    return null
}

export default function MapView({ incidents, onIncidentClick, onCreateIncident, showLayers = true }: MapViewProps) {
    const [drawMode, setDrawMode] = useState(false)
    const [showIncidents, setShowIncidents] = useState(true)
    const [tempMarker, setTempMarker] = useState<[number, number] | null>(null)

    const handlePlaceMarker = (lat: number, lng: number) => {
        if (drawMode) {
            setTempMarker([lat, lng])
            if (onCreateIncident) {
                onCreateIncident(lat, lng)
            }
            setDrawMode(false)
            // Clear temp marker after 2 seconds
            setTimeout(() => setTempMarker(null), 2000)
        }
    }

    // Filter incidents with valid locations
    const mappedIncidents = incidents.filter(inc =>
        inc.location?.latitude && inc.location?.longitude
    )

    return (
        <div className="relative h-full w-full">
            {/* Map Container */}
            <MapContainer
                center={OTTAWA_CENTER}
                zoom={11}
                minZoom={10}
                maxZoom={16}
                className="h-full w-full rounded-lg"
                zoomControl={true}
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                <MapBounds />
                <DrawingTool onPlaceMarker={handlePlaceMarker} enabled={drawMode} />

                {/* Incident Markers */}
                {showIncidents && mappedIncidents.map((incident) => {
                    const lat = incident.location!.latitude
                    const lng = incident.location!.longitude

                    return (
                        <Marker
                            key={incident.incident_id || incident._id}
                            position={[lat, lng]}
                            icon={createIncidentIcon(incident.severity)}
                            eventHandlers={{
                                click: () => onIncidentClick?.(incident)
                            }}
                        >
                            <Popup>
                                <div className="p-2 min-w-[200px]">
                                    <div className="font-semibold mb-1">{incident.title}</div>
                                    <div className="flex gap-2 mb-2">
                                        <Badge variant={incident.severity === 'critical' ? 'destructive' : 'secondary'} className="text-xs">
                                            {incident.severity}
                                        </Badge>
                                        <Badge variant="outline" className="text-xs">
                                            {incident.status}
                                        </Badge>
                                    </div>
                                    {incident.priority_score !== undefined && (
                                        <div className="text-xs text-muted-foreground">
                                            Priority: {incident.priority_score}
                                        </div>
                                    )}
                                </div>
                            </Popup>
                        </Marker>
                    )
                })}

                {/* Temporary marker for new incident */}
                {tempMarker && (
                    <Marker position={tempMarker} icon={createIncidentIcon('medium')}>
                        <Popup>
                            <div className="text-sm font-medium">Creating incident...</div>
                        </Popup>
                    </Marker>
                )}
            </MapContainer>

            {/* Controls Overlay */}
            <div className="absolute top-4 right-4 z-[1000] flex flex-col gap-2">
                {showLayers && (
                    <Card className="p-2 shadow-lg">
                        <div className="text-xs font-medium mb-2 px-1">Layers</div>
                        <div className="space-y-1">
                            <button
                                onClick={() => setShowIncidents(!showIncidents)}
                                className={cn(
                                    "w-full text-left px-2 py-1 rounded text-xs hover:bg-muted transition-colors flex items-center gap-2",
                                    showIncidents && "bg-primary/10 text-primary font-medium"
                                )}
                            >
                                <div className={cn("w-2 h-2 rounded-full", showIncidents ? "bg-primary" : "bg-muted-foreground")} />
                                Incidents ({mappedIncidents.length})
                            </button>
                        </div>
                    </Card>
                )}

                <Button
                    size="sm"
                    variant={drawMode ? 'default' : 'secondary'}
                    onClick={() => setDrawMode(!drawMode)}
                    className="shadow-lg"
                >
                    <Plus className="w-4 h-4 mr-2" />
                    {drawMode ? 'Click Map to Place' : 'Add Incident'}
                </Button>
            </div>

            {/* Empty State */}
            {mappedIncidents.length === 0 && !drawMode && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-[999]">
                    <Card className="p-6 max-w-sm text-center pointer-events-auto shadow-xl">
                        <MapPin className="w-12 h-12 mx-auto text-muted-foreground mb-3" />
                        <h3 className="font-semibold mb-2">No Incidents on Map</h3>
                        <p className="text-sm text-muted-foreground mb-4">
                            No incidents have location data. Click "Add Incident" to create one.
                        </p>
                    </Card>
                </div>
            )}
        </div>
    )
}
