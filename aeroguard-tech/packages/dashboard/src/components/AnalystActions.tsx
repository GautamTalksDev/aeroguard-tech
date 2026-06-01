import React, { useState, useCallback } from 'react'
import axios, { AxiosError } from 'axios'

interface AnalystActionsProps {
  incidentId?: string
  decisionId?: string
  walletAddress?: string
  onActionComplete?: (action: string, result: ActionResult) => void
}

interface ActionResult {
  [key: string]: unknown
}

interface BadgeCheckResponse {
  authorized: boolean
  reason?: string
}

interface FreezeFlowResponse {
  [key: string]: unknown
}

type DecisionAction = 'investigate' | 'ignore' | 'escalate'
type FreezeAction = 'freeze' | 'deny'

const DEFAULT_WALLET_ADDRESS = 'DemoAnalyst1111111111111111111111111'
const DEFAULT_FREEZE_DURATION = 300
const MAX_FREEZE_DURATION = 3600

const BUTTON_STYLES = {
  base: {
    padding: '1rem',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    fontSize: '1rem',
    fontWeight: '600' as const,
    transition: 'all 0.3s',
  },
  investigate: {
    background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)',
    selectedBackground: '#4CAF50',
  },
  ignore: {
    background: 'linear-gradient(135deg, #9E9E9E 0%, #757575 100%)',
    selectedBackground: '#9E9E9E',
  },
  escalate: {
    background: 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)',
    selectedBackground: '#f44336',
  },
  freeze: {
    background: 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)',
  },
  deny: {
    background: 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)',
  },
}

function AnalystActions({
  incidentId,
  decisionId,
  walletAddress = DEFAULT_WALLET_ADDRESS,
  onActionComplete,
}: AnalystActionsProps) {
  const [selectedDecision, setSelectedDecision] = useState<DecisionAction | null>(null)
  const [freezeDuration, setFreezeDuration] = useState(DEFAULT_FREEZE_DURATION)
  const [freezeReason, setFreezeReason] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [lastResult, setLastResult] = useState<ActionResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const getErrorMessage = useCallback((err: unknown): string => {
    if (axios.isAxiosError(err)) {
      return err.response?.data?.detail || err.message
    }
    if (err instanceof Error) {
      return err.message
    }
    return 'An unknown error occurred'
  }, [])

  const handleDecide = useCallback(
    async (action: DecisionAction) => {
      if (!incidentId && !decisionId) {
        setError('No incident or decision ID provided')
        return
      }

      setError(null)
      setIsProcessing(true)

      try {
        const response = await axios.post('/api/v1/analyst/decide', {
          action,
          incident_id: incidentId,
          decision_id: decisionId,
          wallet_address: walletAddress,
          rationale: `Analyst decided to ${action}`,
        })

        setLastResult(response.data)
        setSelectedDecision(action)

        if (onActionComplete) {
          onActionComplete(action, response.data)
        }
      } catch (err) {
        const errorMessage = getErrorMessage(err)
        setError(`Failed to ${action}: ${errorMessage}`)
      } finally {
        setIsProcessing(false)
      }
    },
    [incidentId, decisionId, walletAddress, onActionComplete, getErrorMessage]
  )

  const handleFreezeFlow = useCallback(
    async (action: FreezeAction) => {
      if (!walletAddress) {
        setError('Wallet address required for freeze flow')
        return
      }

      if (action === 'freeze' && !freezeReason.trim()) {
        setError('Please provide a reason for freezing')
        return
      }

      setError(null)
      setIsProcessing(true)

      try {
        const badgeCheck = await axios.post<BadgeCheckResponse>(
          '/api/v1/auth/check-action-auth',
          {
            wallet_address: walletAddress,
            action: 'freeze',
          }
        )

        if (!badgeCheck.data.authorized) {
          setError(`Badge required: ${badgeCheck.data.reason || 'Unknown reason'}`)
          setIsProcessing(false)
          return
        }

        const response = await axios.post<FreezeFlowResponse>(
          '/api/v1/analyst/freeze-flow',
          {
            action,
            wallet_address: walletAddress,
            duration_seconds: freezeDuration,
            reason:
              freezeReason ||
              `Analyst ${action === 'freeze' ? 'froze' : 'denied'} flow`,
            incident_id: incidentId,
            decision_id: decisionId,
          }
        )

        setLastResult(response.data)

        if (onActionComplete) {
          onActionComplete(action, response.data)
        }
      } catch (err) {
        const axiosError = err as AxiosError<{ detail?: { reason?: string } }>
        if (axiosError.response?.status === 403) {
          const reason =
            axiosError.response.data?.detail?.reason || 'Missing required badge'
          setError(`Badge verification failed: ${reason}`)
        } else {
          const errorMessage = getErrorMessage(err)
          setError(`Failed to ${action} flow: ${errorMessage}`)
        }
      } finally {
        setIsProcessing(false)
      }
    },
    [walletAddress, freezeDuration, freezeReason, incidentId, decisionId, onActionComplete, getErrorMessage]
  )

  const isFreezeFrozen = isProcessing || !freezeReason.trim()

  return (
    <div style={{ padding: '1rem' }}>
      {/* Error Display */}
      {error && (
        <div
          style={{
            marginBottom: '1rem',
            padding: '0.75rem',
            background: '#ffebee',
            borderRadius: '6px',
            fontSize: '0.9rem',
            color: '#c62828',
            border: '1px solid #ef5350',
          }}
        >
          ✕ {error}
        </div>
      )}

      {/* Decision Actions */}
      <div
        style={{
          background: '#fff',
          padding: '1.5rem',
          borderRadius: '8px',
          marginBottom: '2rem',
          border: '2px solid #667eea',
        }}
      >
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>🎯 Analyst Decision</h3>

        <div
          style={{
            display: 'flex',
            gap: '1rem',
            flexWrap: 'wrap',
          }}
        >
          <button
            onClick={() => handleDecide('investigate')}
            disabled={isProcessing}
            style={{
              ...BUTTON_STYLES.base,
              flex: 1,
              minWidth: '150px',
              background:
                selectedDecision === 'investigate'
                  ? BUTTON_STYLES.investigate.selectedBackground
                  : BUTTON_STYLES.investigate.background,
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              opacity: isProcessing ? 0.6 : 1,
            }}
          >
