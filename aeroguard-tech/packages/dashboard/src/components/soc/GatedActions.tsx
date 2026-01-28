import React, { useState } from 'react'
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

export default function GatedActions({
  bundle,
  incidentId,
  walletAddress,
  onActionComplete,
  onError
}: GatedActionsProps) {
  const [loading, setLoading] = useState<string | null>(null)
  const [showFreezeModal, setShowFreezeModal] = useState(false)
  const [showDispatchModal, setShowDispatchModal] = useState(false)
  const [freezeConfirmText, setFreezeConfirmText] = useState('')

  if (!bundle) {
    return null
  }

  const { recommendedAction, consensus, voice } = bundle
  const canFreeze = recommendedAction === 'freeze_donation_flow' && consensus.modelsAgree

  const showToast = (message: string, type: 'success' | 'error' = 'error') => {
    // Create toast element
    const toast = document.createElement('div')
    toast.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${type === 'success' ? '#4caf50' : '#f44336'};
      color: white;
      padding: 1rem 1.5rem;
      borderRadius: 8px;
      boxShadow: 0 4px 6px rgba(0, 0, 0, 0.1);
      zIndex: 10000;
      fontSize: 0.9rem;
      fontWeight: 500;
      maxWidth: 400px;
      animation: slideIn 0.3s ease;
    `
    toast.textContent = message
    document.body.appendChild(toast)
    
    // Remove after 5 seconds
    setTimeout(() => {
      toast.style.animation = 'slideOut 0.3s ease'
      setTimeout(() => {
        if (toast.parentNode) {
          toast.parentNode.removeChild(toast)
        }
      }, 300)
    }, 5000)
  }

  const handleRequestEvidence = async () => {
    setLoading('evidence')
    try {
      await requestEvidenceAction(incidentId)
      showToast('Evidence request submitted successfully', 'success')
      onActionComplete?.()
    } catch (error: any) {
      const errorMsg = error.message || 'Failed to request evidence'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
      // Keep UI consistent - don't change state on error
    } finally {
      setLoading(null)
    }
  }

  const handleDispatch = async () => {
    setLoading('dispatch')
    try {
      await dispatchAction(incidentId)
      showToast('Responder dispatched successfully', 'success')
      setShowDispatchModal(false)
      onActionComplete?.()
    } catch (error: any) {
      const errorMsg = error.message || 'Failed to dispatch responder'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
      // Keep UI consistent - don't close modal on error
    } finally {
      setLoading(null)
    }
  }

  const handleFreeze = async () => {
    if (freezeConfirmText !== 'FREEZE') {
      const errorMsg = 'Please type "FREEZE" to confirm'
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
    } catch (error: any) {
      const errorMsg = error.message || 'Failed to freeze donation flow'
      showToast(errorMsg, 'error')
      onError?.(errorMsg)
      // Keep UI consistent - don't close modal on error
    } finally {
      setLoading(null)
    }
  }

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
              e.currentTarget.style.background = '#1976d2'
              e.currentTarget.style.boxShadow = 'var(--shadow-md)'
            }
          }}
          onMouseLeave={(e) => {
            if (loading !== 'dispatch' && walletAddress) {
              e.currentTarget.style.background = '#2196F3'
              e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
            }
          }}
        >
          🚨 Dispatch Responder
        </button>

        {/* Freeze Donation Flow */}
        <button
          onClick={() => setShowFreezeModal(true)}
          disabled={loading === 'freeze' || !canFreeze || !walletAddress}
          style={{
            width: '100%',
            padding: 'var(--spacing-md) var(--spacing-lg)',
            background: canFreeze ? '#FF9800' : '#ccc',
            color: 'white',
            border: 'none',
            borderRadius: 'var(--border-radius-md)',
            fontSize: 'var(--font-size-base)',
            fontWeight: '600',
            cursor: loading === 'freeze' || !canFreeze || !walletAddress ? 'not-allowed' : 'pointer',
            opacity: loading === 'freeze' || !canFreeze || !walletAddress ? 0.6 : 1,
            transition: 'all 0.2s ease',
            boxShadow: 'var(--shadow-sm)'
          }}
          onMouseEnter={(e) => {
            if (loading !== 'freeze' && canFreeze && walletAddress) {
              e.currentTarget.style.background = '#F57C00'
              e.currentTarget.style.boxShadow = 'var(--shadow-md)'
            }
          }}
          onMouseLeave={(e) => {
            if (loading !== 'freeze' && canFreeze && walletAddress) {
              e.currentTarget.style.background = '#FF9800'
              e.currentTarget.style.boxShadow = 'var(--shadow-sm)'
            }
          }}
        >
          ⏸️ Freeze Donation Flow
          {!canFreeze && (
            <span style={{ marginLeft: '0.5rem', fontSize: '0.75rem', opacity: 0.8 }}>
              (Consensus required)
            </span>
          )}
        </button>
      </div>

      {/* Freeze Confirmation Modal */}
      {showFreezeModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white',
            padding: '2rem',
            borderRadius: '12px',
            maxWidth: '600px',
            width: '90%',
            maxHeight: '90vh',
            overflowY: 'auto',
            boxShadow: '0 10px 25px rgba(0, 0, 0, 0.2)'
          }}>
            <h3 style={{
              margin: '0 0 1rem 0',
              fontSize: '1.5rem',
              fontWeight: 600,
              color: '#1a1a1a'
            }}>
              ⚠️ Confirm Freeze Donation Flow
            </h3>

            {/* Consequences */}
            <div style={{
              padding: '1rem',
              background: '#fff3e0',
              borderRadius: '8px',
              marginBottom: '1rem',
              borderLeft: '4px solid #FF9800'
            }}>
              <div style={{
                fontSize: '0.9rem',
                fontWeight: 600,
                marginBottom: '0.5rem',
                color: '#E65100'
              }}>
                Consequences:
              </div>
              <ul style={{
                margin: 0,
                paddingLeft: '1.5rem',
                fontSize: '0.85rem',
                color: '#333',
                lineHeight: '1.6'
              }}>
                <li>All donation flows will be temporarily suspended</li>
                <li>Pending transactions will be held for review</li>
                <li>This action requires consensus from multiple AI models</li>
                <li>An audit log entry will be created</li>
              </ul>
            </div>

            {/* Consensus Votes */}
            <div style={{
              padding: '1rem',
              background: '#f9fafb',
              borderRadius: '8px',
              marginBottom: '1rem'
            }}>
              <div style={{
                fontSize: '0.9rem',
                fontWeight: 600,
                marginBottom: '0.75rem',
                color: '#333'
              }}>
                Consensus Verification
              </div>
              <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                marginBottom: '0.75rem'
              }}>
                <span style={{
                  padding: '0.25rem 0.75rem',
                  borderRadius: '12px',
                  background: consensus.modelsAgree ? '#4caf50' : '#ff9800',
                  color: 'white',
                  fontSize: '0.75rem',
                  fontWeight: 600
                }}>
                  {consensus.modelsAgree ? '✓ Models Agree' : '⚠ Models Disagree'}
                </span>
                <span style={{ fontSize: '0.85rem', color: '#666' }}>
                  {consensus.votes.length} model(s) voted
                </span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {consensus.votes.map((vote, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '0.5rem',
                      background: 'white',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center'
                    }}
                  >
                    <span style={{ color: '#333' }}>{vote.model}</span>
                    <span style={{
                      padding: '0.2rem 0.5rem',
                      borderRadius: '8px',
                      background: vote.confidence >= 0.7 ? '#e8f5e9' : '#fff3e0',
                      color: vote.confidence >= 0.7 ? '#2e7d32' : '#e65100',
                      fontWeight: 600
                    }}>
                      {Math.round(vote.confidence * 100)}%
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Confidence Summary */}
            <div style={{
              padding: '1rem',
              background: '#e3f2fd',
              borderRadius: '8px',
              marginBottom: '1rem',
              borderLeft: '4px solid #2196F3'
            }}>
              <div style={{
                fontSize: '0.85rem',
                color: '#666',
                marginBottom: '0.5rem'
              }}>
                Overall Confidence: <strong>{Math.round(bundle.incidentAnalysis.confidence * 100)}%</strong>
              </div>
              <div style={{
                height: '6px',
                background: '#e0e0e0',
                borderRadius: '3px',
                overflow: 'hidden'
              }}>
                <div style={{
                  height: '100%',
                  width: `${Math.round(bundle.incidentAnalysis.confidence * 100)}%`,
                  background: '#2196F3',
                  borderRadius: '3px'
                }} />
              </div>
            </div>

            {/* Confirmation Input */}
            <div style={{ marginBottom: '1rem' }}>
              <label style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontSize: '0.9rem',
                fontWeight: 600,
                color: '#333'
              }}>
                Type "FREEZE" to confirm:
              </label>
              <input
                type="text"
                value={freezeConfirmText}
                onChange={(e) => setFreezeConfirmText(e.target.value)}
                placeholder="FREEZE"
                style={{
                  width: '100%',
                  padding: '0.75rem',
                  border: '2px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '1rem',
                  fontFamily: 'monospace',
                  textTransform: 'uppercase',
                  letterSpacing: '0.1em'
                }}
              />
            </div>

            {/* Actions */}
            <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'flex-end' }}>
              <button
                onClick={() => {
                  setShowFreezeModal(false)
                  setFreezeConfirmText('')
                }}
                style={{
                  padding: '0.75rem 1.5rem',
                  background: '#ccc',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  fontSize: '0.9rem',
                  fontWeight: 600,
                  cursor: 'pointer'
                }}
              >
                Cancel
              </button>
              <button
                onClick={handleFreeze}
                disabled={loading === 'freeze' || freezeConfirmText !== 'FREEZE'}
                style={{
                  padding: '0.75rem 1.5rem',
                  background: freezeConfirmText === 'FREEZE' ? '#FF9800' : '#ccc',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  fontSize: '0.9rem',
                  fontWeight: 600,
                  cursor: freezeConfirmText === 'FREEZE' ? 'pointer' : 'not-allowed',
                  opacity: freezeConfirmText === 'FREEZE' ? 1 : 0.6
                }}
              >
                {loading === 'freeze' ? 'Freezing...' : 'Confirm Freeze'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Dispatch Confirmation Modal */}
      {showDispatchModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white',
            padding: '2rem',
            borderRadius: '12px',
            maxWidth: '500px',
            width: '90%',
            boxShadow: '0 10px 25px rgba(0, 0, 0, 0.2)'
          }}>
            <h3 style={{
              margin: '0 0 1rem 0',
              fontSize: '1.5rem',
              fontWeight: 600,
              color: '#1a1a1a'
            }}>
              🚨 Dispatch Responder
            </h3>

            {/* Contact Info */}
            <div style={{
              padding: '1rem',
              background: '#e3f2fd',
              borderRadius: '8px',
              marginBottom: '1rem',
              borderLeft: '4px solid #2196F3'
            }}>
              <div style={{
                fontSize: '0.9rem',
                fontWeight: 600,
                marginBottom: '0.5rem',
                color: '#1565c0'
              }}>
                Contact Information
              </div>
              <div style={{
                fontSize: '0.85rem',
                color: '#333',
                lineHeight: '1.6'
              }}>
                <div><strong>Recipient Role:</strong> {voice.recipient_role}</div>
                <div><strong>Call Priority:</strong> {voice.call_priority.toUpperCase()}</div>
              </div>
            </div>

            {/* Message Preview */}
            <div style={{
              padding: '1rem',
              background: '#f9fafb',
              borderRadius: '8px',
              marginBottom: '1rem'
            }}>
              <div style={{
                fontSize: '0.9rem',
                fontWeight: 600,
                marginBottom: '0.5rem',
                color: '#333'
              }}>
                Message Preview
              </div>
              <div style={{
                padding: '0.75rem',
                background: 'white',
                borderRadius: '6px',
                fontSize: '0.85rem',
                lineHeight: '1.6',
                color: '#374151',
                border: '1px solid #e0e0e0'
              }}>
                {voice.message}
              </div>
              {voice.safety_note && (
                <div style={{
                  marginTop: '0.5rem',
                  padding: '0.5rem',
                  background: '#fff3e0',
                  borderRadius: '4px',
                  fontSize: '0.75rem',
                  color: '#e65100',
                  fontStyle: 'italic'
                }}>
                  ⚠️ {voice.safety_note}
                </div>
              )}
            </div>

            {/* Actions */}
            <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'flex-end' }}>
              <button
                onClick={() => setShowDispatchModal(false)}
                style={{
                  padding: '0.75rem 1.5rem',
                  background: '#ccc',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  fontSize: '0.9rem',
                  fontWeight: 600,
                  cursor: 'pointer'
                }}
              >
                Cancel
              </button>
              <button
                onClick={handleDispatch}
                disabled={loading === 'dispatch'}
                style={{
                  padding: '0.75rem 1.5rem',
                  background: '#2196F3',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  fontSize: '0.9rem',
                  fontWeight: 600,
                  cursor: loading === 'dispatch' ? 'not-allowed' : 'pointer',
                  opacity: loading === 'dispatch' ? 0.6 : 1
                }}
              >
                {loading === 'dispatch' ? 'Dispatching...' : 'Confirm Dispatch'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
