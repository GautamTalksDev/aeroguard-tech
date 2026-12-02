import React, { useState, useCallback } from 'react'
import { DecisionBundle } from '../../types/soc'
import {
  dispatchAction,
  freezeAction,
  requestEvidenceAction
} from '../../lib/api'

interface GatedActionsProps {
  bundle: DecisionBundle
  incidentId: string
  walletAddress?: string
  onActionComplete?: () => void
  onError?: (error: string) => void
}

type LoadingState = 'evidence' | 'dispatch' | 'freeze' | null

const FREEZE_CONFIRMATION_TEXT = 'FREEZE'
const TOAST_DURATION_MS = 5000
const TOAST_ANIMATION_DURATION_MS = 300

const showToast = (message: string, type: 'success' | 'error' = 'error'): void => {
  const toast = document.createElement('div')
  const backgroundColor = type === 'success' ? '#4caf50' : '#f44336'
  
  toast.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: ${backgroundColor};
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 8px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    z-index: 10000;
    font-size: 0.9rem;
    font-weight: 500;
    max-width: 400px;
    animation: slideIn 0.3s ease;
  `
  toast.textContent = message
  document.body.appendChild(toast)
  
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease'
    setTimeout(() => {
      toast.parentNode?.removeChild(toast)
    }, TOAST_ANIMATION_DURATION_MS)
  }, TOAST_DURATION_MS)
}

export default function GatedActions({
  bundle,
  incidentId,
  walletAddress,
  onActionComplete,
  onError
}: GatedActionsProps): React.ReactElement | null {
  const [loading, setLoading] = useState<LoadingState>(null)
  const [showFreezeModal, setShowFreezeModal] = useState(false)
  const [showDispatchModal, setShowDispatchModal] = useState(false)
  const [freezeConfirmText, setFreezeConfirmText] = useState('')

  if (!bundle) {
    return null
  }

  const { recommendedAction, consensus, voice } = bundle
  const canFreeze = recommendedAction === 'freeze_donation_flow' && consensus.modelsAgree

  const handleRequestEvidence = useCallback(async (): Promise<void> => {
    setLoading('evidence')
    try {
      await requestEvidenceAction(incidentId)
      showToast('Evidence request submitted successfully', 'success')
      onActionComplete?.()
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Failed to request evidence'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
    } finally {
      setLoading(null)
    }
  }, [incidentId, onActionComplete, onError])

  const handleDispatch = useCallback(async (): Promise<void> => {
    setLoading('dispatch')
    try {
      await dispatchAction(incidentId)
      showToast('Responder dispatched successfully', 'success')
      setShowDispatchModal(false)
      onActionComplete?.()
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Failed to dispatch responder'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
    } finally {
      setLoading(null)
    }
  }, [incidentId, onActionComplete, onError])

  const handleFreeze = useCallback(async (): Promise<void> => {
    if (freezeConfirmText !== FREEZE_CONFIRMATION_TEXT) {
      const errorMsg = `Please type "${FREEZE_CONFIRMATION_TEXT}" to confirm`
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
      return
    }

    setLoading('freeze')
    try {
      await freezeAction(incidentId)
      showToast('Donation flow frozen successfully', 'success')
      setShowFreezeModal(false)
      setFreezeConfirmText('')
      onActionComplete?.()
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'Failed to freeze donation flow'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
    } finally {
      setLoading(null)
    }
  }, [freezeConfirmText, incidentId, onActionComplete, onError])

  const closeFreezeModal = useCallback((): void => {
    setShowFreezeModal(false)
    setFreezeConfirmText('')
  }, [])

  const closeDispatchModal = useCallback((): void => {
    setShowDispatchModal(false)
  }, [])

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <h4 style={{
        margin: '0 0 1rem 0',
        fontSize: 'var(--font-size-lg)',
        fontWeight: '600',
        color: '#1a1a1a'
      }}>
        Actions
      </h4>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {/* Request Evidence */}
        <button
          onClick={handleRequestEvidence}
          disabled={loading === 'evidence'}
          style={{
            width: '100%',
            padding: 'var(--spacing-md) var(--spacing-lg)',
            background: '#9E9E9E',
            color: 'white',
            border: 'none',
            borderRadius: 'var(--border-radius-md)',
            fontSize: 'var(--font-size-base)',
            fontWeight: '600',
            cursor: loading === 'evidence' ? 'not-allowed' : 'pointer',
            opacity: loading === 'evidence' ? 0.6 : 1,
            transition: 'all 0.2s ease',
            boxShadow: 'var(--shadow-sm)'
          }}
          onMouseEnter={(e) => {
            if (loading !== 'evidence') {
              e.currentTarget.style.background = '#757575'
              e.currentTarget.style.boxShadow = 'var(--shadow-md)'
            }
          }}
          onMouseLeave={(e) => {
            if (loading !== 'evidence') {
              e.currentTarget.style.background = '#9E9E9E'
              e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
            }
          }}
        >
          {loading === 'evidence' ? 'Requesting...' : '📋 Request More Evidence'}
        </button>

        {/* Dispatch Responder */}
        <button
          onClick={() => setShowDispatchModal(true)}
          disabled={loading === 'dispatch' || !walletAddress}
          style={{
            width: '100%',
            padding: 'var(--spacing-md) var(--spacing-lg)',
            background: '#2196F3',
            color: 'white',
            border: 'none',
            borderRadius: 'var(--border-radius-md)',
            fontSize: 'var(--font-size-base)',
            fontWeight: '600',
            cursor: loading === 'dispatch' || !walletAddress ? 'not-allowed' : 'pointer',
            opacity: loading === 'dispatch' || !walletAddress ? 0.6 : 1,
            transition: 'all 0.2s ease',
            boxShadow: 'var(--shadow-sm)'
          }}
          onMouseEnter={(e) => {
            if (loading !== 'dispatch' && walletAddress) {
