import axios from 'axios'
import { Incident, IncidentStatus, DecisionBundle, DecisionLogEntry } from '../types/soc'

// Use environment variable for API base URL, fallback to port 8000
// Explicitly use port 8000 to match backend server (not 3000)
const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1' // Explicitly use port 8000 as fallback

/**
 * API Client for AeroGuard SOC Dashboard
 * 
 * This module provides a clean interface for API calls.
 * Backend implementation is not required - these functions
 * structure the frontend for future integration.
 */

export interface FetchIncidentsParams {
  limit?: number
  sortBy?: 'priority_score' | 'conflict_score' | 'confidence' | 'created_at'
  order?: 'asc' | 'desc'
  severity?: 'low' | 'medium' | 'high' | 'critical'
  status?: IncidentStatus
  search?: string
}

export interface FetchIncidentsResponse {
  incidents: any[]
  count: number
  limit: number
  sort_by: string
  order: string
}

/**
 * Fetch incidents from the API
 * 
 * @param params - Query parameters for filtering and sorting
 * @returns Promise with incidents data
 */
export async function fetchIncidents(
  params: FetchIncidentsParams = {}
): Promise<FetchIncidentsResponse> {
  const {
    limit = 100,
    sortBy = 'priority_score',
    order = 'desc',
    severity,
    status,
    search
  } = params

  const queryParams = new URLSearchParams({
    limit: limit.toString(),
    sort_by: sortBy,
    order
  })

  if (severity) {
    queryParams.append('severity', severity)
  }

  if (status) {
    queryParams.append('status', status)
  }

  if (search) {
    queryParams.append('search', search)
  }

  try {
    // Ensure we use the correct URL (with trailing slash to avoid redirect)
    const url = `${API_BASE}/incidents/?${queryParams.toString()}`
    console.log('[API] Fetching incidents from:', url)

    const response = await axios.get<FetchIncidentsResponse>(
      url,
      {
        timeout: 10000,  // 10 second timeout
        headers: {
          'Content-Type': 'application/json'
        }
      }
    )
    return response.data
  } catch (error: any) {
    // Log full error for debugging
    console.error('[API] Fetch error:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status,
      url: error.config?.url
    })
    // Re-throw with more context
    throw new Error(
      `Failed to fetch incidents: ${error.response?.data?.detail || error.message || 'Network error'}`
    )
  }
}

/**
 * Update incident status
 * 
 * @param id - Incident ID
 * @param status - New status
 * @returns Promise with updated incident data
 */
export async function updateIncidentStatus(
  id: string,
  status: IncidentStatus
): Promise<Incident> {
  try {
    const response = await axios.patch<{ incident: Incident }>(
      `${API_BASE}/incidents/${id}/status`,
      { status },
      {
        timeout: 15000  // Increased timeout to allow for MongoDB connection fallback
      }
    )
    return response.data.incident
  } catch (error: any) {
    throw new Error(
      `Failed to update incident status: ${error.response?.data?.detail || error.message}`
    )
  }
}

/**
 * Get a single incident by ID
 * 
 * @param id - Incident ID
 * @returns Promise with incident data
 */
export async function fetchIncident(id: string): Promise<Incident> {
  try {
    const response = await axios.get<{ incident: Incident }>(
      `${API_BASE}/incidents/${id}`,
      {
        timeout: 15000  // Increased timeout to allow for MongoDB connection fallback
      }
    )
    return response.data.incident
  } catch (error: any) {
    throw new Error(
      `Failed to fetch incident: ${error.response?.data?.detail || error.message}`
    )
  }
}

/**
 * Decision Bundle API Functions
 */

export async function createDecisionBundle(
  incidentId: string,
  bundle: Partial<DecisionBundle>
): Promise<DecisionBundle> {
  try {
    const response = await axios.post<{ bundle: DecisionBundle; bundle_id: string; status: string }>(
      `${API_BASE}/decision-bundles/`,
      {
        ...bundle,
        incident_id: incidentId
      },
      {
        timeout: 15000
      }
    )
    return response.data.bundle || { ...bundle, bundle_id: response.data.bundle_id } as DecisionBundle
  } catch (error: any) {
    throw new Error(
      `Failed to create decision bundle: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function getDecisionBundle(bundleId: string): Promise<DecisionBundle> {
  try {
    const response = await axios.get<{ bundle: DecisionBundle }>(
      `${API_BASE}/decision-bundles/${bundleId}`,
      {
        timeout: 15000
      }
    )
    return response.data.bundle
  } catch (error: any) {
    throw new Error(
      `Failed to fetch decision bundle: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function getDecisionBundlesForIncident(
  incidentId: string,
  limit: number = 50
): Promise<DecisionBundle[]> {
  try {
    const response = await axios.get<{ bundles: DecisionBundle[]; count: number }>(
      `${API_BASE}/decision-bundles/incident/${incidentId}?limit=${limit}`,
      {
        timeout: 15000
      }
    )
    return response.data.bundles
  } catch (error: any) {
    throw new Error(
      `Failed to fetch decision bundles: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function getDecisionLog(bundleId: string): Promise<DecisionLogEntry[]> {
  try {
    const response = await axios.get<{ decision_log: DecisionLogEntry[] }>(
      `${API_BASE}/decision-bundles/${bundleId}/log`,
      {
        timeout: 15000
      }
    )
    return response.data.decision_log
  } catch (error: any) {
    throw new Error(
      `Failed to fetch decision log: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function dispatchIncident(
  bundleId: string,
  walletAddress: string,
  overrideReason?: string
): Promise<DecisionBundle> {
  try {
    const response = await axios.post<{ bundle: DecisionBundle; status: string; log_entry: DecisionLogEntry }>(
      `${API_BASE}/decision-bundles/${bundleId}/dispatch`,
      {
        wallet_address: walletAddress,
        override_reason: overrideReason
      },
      {
        timeout: 15000
      }
    )
    return response.data.bundle
  } catch (error: any) {
    throw new Error(
      `Failed to dispatch incident: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function freezeIncident(
  bundleId: string,
  durationSeconds: number,
  walletAddress: string,
  reason: string
): Promise<DecisionBundle> {
  try {
    const response = await axios.post<{ bundle: DecisionBundle; status: string; duration_seconds: number; log_entry: DecisionLogEntry }>(
      `${API_BASE}/decision-bundles/${bundleId}/freeze`,
      {
        duration_seconds: durationSeconds,
        wallet_address: walletAddress,
        reason
      },
      {
        timeout: 15000
      }
    )
    return response.data.bundle
  } catch (error: any) {
    throw new Error(
      `Failed to freeze incident: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function requestEvidence(
  bundleId: string,
  evidenceTypes: string[],
  priority: string = 'medium',
  walletAddress?: string
): Promise<DecisionBundle> {
  try {
    const response = await axios.post<{ bundle: DecisionBundle; status: string; evidence_requests: any[]; log_entry: DecisionLogEntry }>(
      `${API_BASE}/decision-bundles/${bundleId}/request-evidence`,
      {
        evidence_types: evidenceTypes,
        priority,
        wallet_address: walletAddress
      },
      {
        timeout: 15000
      }
    )
    return response.data.bundle
  } catch (error: any) {
    throw new Error(
      `Failed to request evidence: ${error.response?.data?.detail || error.message}`
    )
  }
}

/**
 * Incident-level action endpoints
 */

export async function dispatchAction(incidentId: string): Promise<void> {
  try {
    await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/dispatch`,
      {},
      { timeout: 15000 }
    )
  } catch (error: any) {
    throw new Error(
      `Failed to dispatch: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function freezeAction(incidentId: string): Promise<void> {
  try {
    await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/freeze`,
      {},
      { timeout: 15000 }
    )
  } catch (error: any) {
    throw new Error(
      `Failed to freeze: ${error.response?.data?.detail || error.message}`
    )
  }
}

export async function requestEvidenceAction(incidentId: string): Promise<void> {
  try {
    await axios.post(
      `${API_BASE}/incidents/${incidentId}/actions/request-evidence`,
      {},
      { timeout: 15000 }
    )
  } catch (error: any) {
    throw new Error(
      `Failed to request evidence: ${error.response?.data?.detail || error.message}`
    )
  }
}

