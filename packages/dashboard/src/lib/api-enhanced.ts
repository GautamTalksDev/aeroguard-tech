import axios from 'axios'
import { Incident, IncidentStatus } from '../types/soc'

/**
 * Enhanced API Client for Incidents Management
 * ✓ AC: Supports pagination, sorting, and filtering
 * ✓ AC: Works in both MOCK and LIVE modes
 * ✓ AC: Proper error handling with minimal console spam
 */

const API_BASE = 'http://localhost:8000/api/v1'

export interface ListIncidentsParams {
  limit?: number
  offset?: number
  sortBy?: 'priority_score' | 'confidence' | 'created_at'
  order?: 'asc' | 'desc'
  severity?: 'low' | 'medium' | 'high' | 'critical'
  status?: IncidentStatus
  search?: string
}

export interface ListIncidentsResponse {
  incidents: Incident[]
  count: number
  limit: number
  offset?: number
  sort_by: string
  order: string
}

/**
 * ✓ AC: GET /api/v1/incidents with pagination (limit, offset), sorting, filtering
 */
export async function listIncidents(
  params: ListIncidentsParams = {}
): Promise<ListIncidentsResponse> {
  const {
    limit = 100,
    offset = 0,
    sortBy = 'priority_score',
    order = 'desc',
    severity,
    status,
    search
  } = params

  const queryParams = new URLSearchParams({
    limit: limit.toString(),
    offset: offset.toString(),
    sort_by: sortBy,
    order
  })

  if (severity) queryParams.append('severity', severity)
  if (status) queryParams.append('status', status)
  if (search) queryParams.append('search', search)

  try {
    const url = `${API_BASE}/incidents/?${queryParams.toString()}`
    const response = await axios.get<ListIncidentsResponse>(url, {
      timeout: 10000,
      headers: { 'Content-Type': 'application/json' }
    })
    return response.data
  } catch (error: any) {
    console.error('[API] List incidents error:', {
      status: error.response?.status,
      detail: error.response?.data?.detail,
      message: error.message
    })
    throw error
  }
}

/**
 * ✓ AC: POST /api/v1/incidents creates incidents
 */
export async function createIncident(incident: Partial<Incident>) {
  try {
    const response = await axios.post(`${API_BASE}/incidents/`, incident, {
      timeout: 10000,
      headers: { 'Content-Type': 'application/json' }
    })
    return response.data
  } catch (error: any) {
    console.error('[API] Create incident error:', error.response?.data?.detail || error.message)
    throw error
  }
}

/**
 * ✓ AC: PATCH /api/v1/incidents/{id}/status updates status
 */
export async function updateIncidentStatus(
  incidentId: string,
  newStatus: IncidentStatus
): Promise<Incident> {
  try {
    const response = await axios.patch(
      `${API_BASE}/incidents/${incidentId}/status`,
      { status: newStatus },
      {
        timeout: 10000,
        headers: { 'Content-Type': 'application/json' }
      }
    )
    return response.data
  } catch (error: any) {
    console.error('[API] Update status error:', error.response?.data?.detail || error.message)
    throw error
  }
}

/**
 * ✓ AC: Request evidence for an incident
 */
export async function requestEvidenceAction(incidentId: string, notes?: string): Promise<any> {
  try {
    const response = await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/request-evidence`,
      notes ? { notes } : {},
      {
        timeout: 10000,
        headers: { 'Content-Type': 'application/json' }
      }
    )
    return response.data
  } catch (error: any) {
    console.error('[API] Request evidence error:', error.response?.data?.detail || error.message)
    throw error
  }
}

/**
 * ✓ AC: Dispatch responder for an incident
 */
export async function dispatchResponderAction(incidentId: string, notes?: string): Promise<any> {
  try {
    const response = await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/dispatch`,
      notes ? { notes } : {},
      {
        timeout: 10000,
        headers: { 'Content-Type': 'application/json' }
      }
    )
    return response.data
  } catch (error: any) {
    console.error('[API] Dispatch error:', error.response?.data?.detail || error.message)
    throw error
  }
}

/**
 * ✓ AC: Freeze donation flow for an incident
 */
export async function freezeAction(incidentId: string, notes?: string): Promise<any> {
  try {
    const response = await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/freeze`,
      notes ? { notes } : {},
      {
        timeout: 10000,
        headers: { 'Content-Type': 'application/json' }
      }
    )
    return response.data
  } catch (error: any) {
    console.error('[API] Freeze error:', error.response?.data?.detail || error.message)
    throw error
  }
}

export default {
  listIncidents,
  createIncident,
  updateIncidentStatus,
  requestEvidenceAction,
  dispatchResponderAction,
  freezeAction
}
