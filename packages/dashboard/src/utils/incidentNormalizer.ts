import { Incident } from '../types/soc'

/**
 * Normalize API incident data to the standard Incident type
 * Handles both old format (incident_id, priority_score) and new format (id, priorityScore)
 */
export function normalizeIncident(data: any): Incident {
  // If already in new format, return as-is (with defaults)
  if (data.id && data.priorityScore !== undefined) {
    return {
      id: data.id,
      title: data.title || '',
      location: data.location || { lat: 0, lng: 0, label: 'Unknown' },
      priorityScore: data.priorityScore,
      severity: data.severity || 'medium',
      confidence: data.confidence || 0.5,
      explanation: data.explanation || '',
      status: data.status || 'new',
      createdAt: data.createdAt || new Date().toISOString(),
      evidence: data.evidence || [],
      ...data
    }
  }

  // Convert old format to new format
  const priorityScore = data.priority_score !== undefined 
    ? Math.round(data.priority_score * 100) 
    : (data.priorityScore || 0)

  const severity = data.severity || (
    priorityScore >= 75 ? 'critical' :
    priorityScore >= 50 ? 'high' :
    priorityScore >= 25 ? 'medium' : 'low'
  )

  return {
    id: data.incident_id || data.id || `inc_${Date.now()}`,
    title: data.title || 'Untitled Incident',
<<<<<<< HEAD
    location: (() => {
      // Handle different location formats
      if (data.location) {
        // If location has latitude/longitude, convert to lat/lng
        if (data.location.latitude !== undefined && data.location.longitude !== undefined) {
          return {
            lat: data.location.latitude,
            lng: data.location.longitude,
            label: data.location.label || 'Unknown'
          }
        }
        // If already in lat/lng format, use as-is
        if (data.location.lat !== undefined && data.location.lng !== undefined) {
          return {
            lat: data.location.lat,
            lng: data.location.lng,
            label: data.location.label || 'Unknown'
          }
        }
      }
      // Fallback to default
      return {
        lat: data.lat || 0,
        lng: data.lng || 0,
        label: data.location_label || data.location?.label || 'Unknown'
      }
    })(),
=======
    location: data.location || {
      lat: data.lat || 0,
      lng: data.lng || 0,
      label: data.location_label || data.location?.label || 'Unknown'
    },
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    priorityScore,
    severity,
    confidence: data.confidence !== undefined ? data.confidence : (data.confidence_score || 0.5),
    explanation: data.explanation || data.description || '',
    status: data.status || 'new',
    createdAt: data.createdAt || data.created_at || new Date().toISOString(),
    evidence: data.evidence || [],
    // Keep old fields for backward compatibility
    incident_id: data.incident_id || data.id,
    description: data.description,
    priority_score: data.priority_score,
    conflict_score: data.conflict_score,
    signals: data.signals,
    missing_evidence: data.missing_evidence,
    hypotheses: data.hypotheses,
    key_signals: data.key_signals,
    ...data
  }
}

