import React, { useState, useEffect } from 'react'
import { DecisionBundle } from '../../types/soc'

interface DemoProofData {
  lastAILatency?: number
  modelsUsed?: string[]
  consensusResult?: {
    modelsAgree: boolean
    votes: Array<{ model: string; vote: string; confidence: number }>
  }
  solanaStatus?: 'real' | 'mocked'
  elevenlabsStatus?: 'real' | 'mocked'
  lastUpdate?: string
}

interface DemoProofDrawerProps {
  bundle?: DecisionBundle | null
  incidentId?: string
}

interface DecisionLog {
  actionType: string
  modelMeta?: { service: string }
  details?: Record<string, unknown>
}

const STYLES = {
  toggleButton: {
    position: 'fixed' as const,
    bottom: '20px',
    right: '20px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    borderRadius: '8px 8px 0 0',
    padding: '0.75rem 1.5rem',
    fontSize: '0.85rem',
    fontWeight: 600,
    cursor: 'pointer',
    boxShadow: '0 -2px 8px rgba(0, 0, 0, 0.2)',
    zIndex: 999,
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    transition: 'all 0.2s ease',
  },
  drawer: {
    position: 'fixed' as const,
    bottom: 0,
    right: '20px',
    width: '400px',
    maxHeight: '60vh',
    background: 'white',
    border: '1px solid #e5e7eb',
    borderBottom: 'none',
    borderRadius: '12px 12px 0 0',
    boxShadow: '0 -4px 12px rgba(0, 0, 0, 0.15)',
    zIndex: 998,
    display: 'flex',
    flexDirection: 'column' as const,
    overflow: 'hidden',
  },
  drawerHeader: {
    padding: '1rem 1.5rem',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  drawerTitle: {
    margin: 0,
    fontSize: '1rem',
    fontWeight: 600,
  },
  closeButton: {
    background: 'rgba(255, 255, 255, 0.2)',
    border: 'none',
    color: 'white',
    borderRadius: '4px',
    width: '24px',
    height: '24px',
    cursor: 'pointer',
    fontSize: '1rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    lineHeight: 1,
  },
  drawerContent: {
    padding: '1.5rem',
    overflowY: 'auto' as const,
    flex: 1,
  },
  emptyState: {
    textAlign: 'center' as const,
    color: '#666',
    padding: '2rem 0',
    fontSize: '0.9rem',
  },
  sectionLabel: {
    fontSize: '0.75rem',
    color: '#666',
    marginBottom: '0.5rem',
    fontWeight: 600,
    textTransform: 'uppercase' as const,
    letterSpacing: '0.5px',
  },
  sectionContainer: {
    marginBottom: '1.5rem',
  },
}

const getModelColor = (model: string): { bg: string; text: string; border: string } => {
  if (model.toLowerCase().includes('gemini')) {
    return { bg: '#e8f5e9', text: '#2e7d32', border: '#4caf50' }
  }
  if (model.toLowerCase().includes('fallback')) {
    return { bg: '#fff3e0', text: '#e65100', border: '#ff9800' }
  }
  return { bg: '#e3f2fd', text: '#1565c0', border: '#2196f3' }
}

const getLatencyLabel = (latency: number): string => {
  if (latency < 1000) return 'Fast'
  if (latency < 3000) return 'Moderate'
  return 'Slow'
}

const getStatusColor = (isReal: boolean): { bg: string; text: string; border: string } => {
  return isReal
    ? { bg: '#e8f5e9', text: '#2e7d32', border: '#4caf50' }
    : { bg: '#fff3e0', text: '#e65100', border: '#ff9800' }
}

const getStatusIcon = (isReal: boolean): string => {
  return isReal ? '✓' : '⚠'
}

const getStatusLabel = (isReal: boolean, realLabel: string, mockedLabel: string): string => {
  return isReal ? realLabel : mockedLabel
}

async function fetchIncidentData(incidentId: string): Promise<DecisionLog[] | null> {
  try {
    const response = await fetch(`/api/v1/incidents/${incidentId}`)
    if (!response.ok) return null
    const data = await response.json()
    return data.decision_logs || []
  } catch {
    return null
  }
}

function getSolanaStatus(decisionLogs: DecisionLog[]): 'real' | 'mocked' | undefined {
  const freezeLog = decisionLogs.find(
    (log) => log.actionType === 'freeze' && log.modelMeta?.service === 'solana_control'
  )

  if (!freezeLog) return undefined

  const solanaTransaction = freezeLog.details?.solana_transaction as Record<string, unknown> | undefined
  return solanaTransaction?.status === 'mocked' ? 'mocked' : 'real'
}

function getElevenLabsStatus(decisionLogs: DecisionLog[]): 'real' | 'mocked' | undefined {
  const dispatchLog = decisionLogs.find(
    (log) => log.actionType === 'dispatch' && log.modelMeta?.service === 'elevenlabs'
  )

  if (!dispatchLog) return undefined

  const dispatchResult = (dispatchLog.details?.dispatch_result ||
    dispatchLog.details?.callResult) as Record<string, unknown> | undefined

  if (!dispatchResult) return undefined

  return dispatchResult.mock === true || dispatchResult.status === 'mock_dispatched'
    ? 'mocked'
    : 'real'
}

export default function DemoProofDrawer({ bundle, incidentId }: DemoProofDrawerProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [proofData, setProofData] = useState<DemoProofData>({})

  useEffect(() => {
    if (bundle) {
      const data: DemoProofData = {
        lastAILatency: bundle.meta?.latency_ms,
        modelsUsed: bundle.meta?.models_used || [],
        consensusResult: bundle.consensus
          ? {
              modelsAgree: bundle.consensus.modelsAgree,
              votes: bundle.consensus.votes,
            }
          : undefined,
        lastUpdate: bundle.timestamp,
      }
      setProofData(data)
    }
  }, [bundle])

  useEffect(() => {
    const loadServiceStatuses = async () => {
      if (!incidentId) return

      const decisionLogs = await fetchInc
