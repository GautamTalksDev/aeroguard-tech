import React, { useState } from 'react'
import axios from 'axios'

interface AnalystActionsProps {
  incidentId?: string
  decisionId?: string
  walletAddress?: string
  onActionComplete?: (action: string, result: any) => void
}

type DecisionAction = 'investigate' | 'ignore' | 'escalate'
type FreezeAction = 'freeze' | 'deny'

function AnalystActions({ 
  incidentId, 
  decisionId, 
  walletAddress = 'DemoAnalyst1111111111111111111111111',
  onActionComplete 
}: AnalystActionsProps) {
  const [selectedDecision, setSelectedDecision] = useState<DecisionAction | null>(null)
  const [freezeDuration, setFreezeDuration] = useState(300)
  const [freezeReason, setFreezeReason] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [lastResult, setLastResult] = useState<any>(null)

  const handleDecide = async (action: DecisionAction) => {
    if (!incidentId && !decisionId) {
      alert('No incident or decision ID provided')
      return
    }

    setIsProcessing(true)
    try {
      const response = await axios.post('/api/v1/analyst/decide', {
        action,
        incident_id: incidentId,
        decision_id: decisionId,
        wallet_address: walletAddress,
        rationale: `Analyst decided to ${action}`
      })

      setLastResult(response.data)
      setSelectedDecision(action)
      
      if (onActionComplete) {
        onActionComplete(action, response.data)
      }
    } catch (error: any) {
      console.error('Decide action error:', error)
      alert(`Failed to ${action}: ${error.response?.data?.detail || error.message}`)
    } finally {
      setIsProcessing(false)
    }
  }

  const handleFreezeFlow = async (action: FreezeAction) => {
    if (!walletAddress) {
      alert('Wallet address required for freeze flow')
      return
    }

    if (action === 'freeze' && !freezeReason.trim()) {
      alert('Please provide a reason for freezing')
      return
    }

    setIsProcessing(true)
    try {
      // First verify badge
      const badgeCheck = await axios.post('/api/v1/auth/check-action-auth', {
        wallet_address: walletAddress,
        action: 'freeze'
      })

      if (!badgeCheck.data.authorized) {
        alert(`Badge required: ${badgeCheck.data.reason}`)
        setIsProcessing(false)
        return
      }

      // Call freeze flow endpoint
      const response = await axios.post('/api/v1/analyst/freeze-flow', {
        action,
        wallet_address: walletAddress,
        duration_seconds: freezeDuration,
        reason: freezeReason || `Analyst ${action === 'freeze' ? 'froze' : 'denied'} flow`,
        incident_id: incidentId,
        decision_id: decisionId
      })

      setLastResult(response.data)
      
      if (onActionComplete) {
        onActionComplete(action, response.data)
      }
    } catch (error: any) {
      console.error('Freeze flow error:', error)
      if (error.response?.status === 403) {
        alert(`Badge verification failed: ${error.response.data.detail?.reason || 'Missing required badge'}`)
      } else {
        alert(`Failed to ${action} flow: ${error.response?.data?.detail || error.message}`)
      }
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <div style={{ padding: '1rem' }}>
      {/* Decision Actions */}
      <div style={{
        background: '#fff',
        padding: '1.5rem',
        borderRadius: '8px',
        marginBottom: '2rem',
        border: '2px solid #667eea'
      }}>
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>
          🎯 Analyst Decision
        </h3>
        
        <div style={{ 
          display: 'flex', 
          gap: '1rem',
          flexWrap: 'wrap'
        }}>
          <button
            onClick={() => handleDecide('investigate')}
            disabled={isProcessing}
            style={{
              flex: 1,
              minWidth: '150px',
              padding: '1rem',
              background: selectedDecision === 'investigate' 
                ? '#4CAF50' 
                : 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              opacity: isProcessing ? 0.6 : 1,
              transition: 'all 0.3s'
            }}
          >
            🔍 Investigate
          </button>

          <button
            onClick={() => handleDecide('ignore')}
            disabled={isProcessing}
            style={{
              flex: 1,
              minWidth: '150px',
              padding: '1rem',
              background: selectedDecision === 'ignore'
                ? '#9E9E9E'
                : 'linear-gradient(135deg, #9E9E9E 0%, #757575 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              opacity: isProcessing ? 0.6 : 1,
              transition: 'all 0.3s'
            }}
          >
            ⏭️ Ignore
          </button>

          <button
            onClick={() => handleDecide('escalate')}
            disabled={isProcessing}
            style={{
              flex: 1,
              minWidth: '150px',
              padding: '1rem',
              background: selectedDecision === 'escalate'
                ? '#f44336'
                : 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              opacity: isProcessing ? 0.6 : 1,
              transition: 'all 0.3s'
            }}
          >
            🚨 Escalate
          </button>
        </div>

        {selectedDecision && (
          <div style={{
            marginTop: '1rem',
            padding: '0.75rem',
            background: '#e8f5e9',
            borderRadius: '6px',
            fontSize: '0.9rem',
            color: '#2e7d32'
          }}>
            ✓ Decision recorded: <strong>{selectedDecision}</strong>
          </div>
        )}
      </div>

      {/* Freeze Flow Actions */}
      <div style={{
        background: '#fff',
        padding: '1.5rem',
        borderRadius: '8px',
        marginBottom: '2rem',
        border: '2px solid #FF9800'
      }}>
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>
          ⏸️ Freeze Flow (Requires Badge)
        </h3>

        <div style={{ marginBottom: '1rem' }}>
          <label style={{ 
            display: 'block', 
            marginBottom: '0.5rem',
            fontWeight: '600',
            fontSize: '0.9rem'
          }}>
            Duration (seconds)
          </label>
          <input
            type="number"
            min="1"
            max="3600"
            value={freezeDuration}
            onChange={(e) => setFreezeDuration(parseInt(e.target.value) || 300)}
            style={{
              width: '100%',
              padding: '0.5rem',
              borderRadius: '6px',
              border: '1px solid #ddd',
              fontSize: '1rem'
            }}
          />
        </div>

        <div style={{ marginBottom: '1rem' }}>
          <label style={{ 
            display: 'block', 
            marginBottom: '0.5rem',
            fontWeight: '600',
            fontSize: '0.9rem'
          }}>
            Reason (required for freeze)
          </label>
          <textarea
            value={freezeReason}
            onChange={(e) => setFreezeReason(e.target.value)}
            placeholder="Enter reason for freezing flow..."
            rows={3}
            style={{
              width: '100%',
              padding: '0.5rem',
              borderRadius: '6px',
              border: '1px solid #ddd',
              fontSize: '0.9rem',
              fontFamily: 'inherit',
              resize: 'vertical'
            }}
          />
        </div>

        <div style={{ 
          display: 'flex', 
          gap: '1rem'
        }}>
          <button
            onClick={() => handleFreezeFlow('freeze')}
            disabled={isProcessing || !freezeReason.trim()}
            style={{
              flex: 1,
              padding: '1rem',
              background: isProcessing || !freezeReason.trim()
                ? '#ccc'
                : 'linear-gradient(135deg, #FF9800 0%, #F57C00 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: isProcessing || !freezeReason.trim() ? 'not-allowed' : 'pointer',
              transition: 'all 0.3s'
            }}
          >
            ⏸️ Freeze Flow
          </button>

          <button
            onClick={() => handleFreezeFlow('deny')}
            disabled={isProcessing}
            style={{
              flex: 1,
              padding: '1rem',
              background: isProcessing
                ? '#ccc'
                : 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              transition: 'all 0.3s'
            }}
          >
            🚫 Deny Flow
          </button>
        </div>

        <div style={{
          marginTop: '1rem',
          padding: '0.75rem',
          background: '#fff3e0',
          borderRadius: '6px',
          fontSize: '0.85rem',
          color: '#E65100'
        }}>
          ⚠️ Freeze/Deny requires "Verified Analyst" badge
        </div>
      </div>

      {/* Last Result */}
      {lastResult && (
        <div style={{
          background: '#fff',
          padding: '1rem',
          borderRadius: '8px',
          border: '2px solid #4CAF50'
        }}>
          <h4 style={{ marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666' }}>
            Last Action Result
          </h4>
          <pre style={{
            background: '#f5f5f5',
            padding: '0.75rem',
            borderRadius: '6px',
            fontSize: '0.85rem',
            overflow: 'auto',
            maxHeight: '200px'
          }}>
            {JSON.stringify(lastResult, null, 2)}
          </pre>
        </div>
      )}
    </div>
  )
}

export default AnalystActions

