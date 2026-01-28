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

export default function DemoProofDrawer({ bundle, incidentId }: DemoProofDrawerProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [proofData, setProofData] = useState<DemoProofData>({})

  // Update proof data when bundle changes
  useEffect(() => {
    if (bundle) {
      const data: DemoProofData = {
        lastAILatency: bundle.meta?.latency_ms,
        modelsUsed: bundle.meta?.models_used || [],
        consensusResult: bundle.consensus ? {
          modelsAgree: bundle.consensus.modelsAgree,
          votes: bundle.consensus.votes
        } : undefined,
        lastUpdate: bundle.timestamp
      }
      setProofData(data)
    }
  }, [bundle])

  // Check Solana status from decision logs
  useEffect(() => {
    const checkSolanaStatus = async () => {
      if (!incidentId) return
      
      try {
        const response = await fetch(`/api/v1/incidents/${incidentId}`)
        if (response.ok) {
          const data = await response.json()
          const decisionLogs = data.decision_logs || []
          
          // Find freeze action
          const freezeLog = decisionLogs.find((log: any) => 
            log.actionType === 'freeze' && log.modelMeta?.service === 'solana_control'
          )
          
          if (freezeLog) {
            const solanaTx = freezeLog.details?.solana_transaction
            const status = solanaTx?.status === 'mocked' ? 'mocked' : 'real'
            setProofData(prev => ({ ...prev, solanaStatus: status }))
          }
        }
      } catch (error) {
        console.error('Failed to check Solana status:', error)
      }
    }
    
    checkSolanaStatus()
  }, [incidentId])

  // Check ElevenLabs status from decision logs
  useEffect(() => {
    const checkElevenLabsStatus = async () => {
      if (!incidentId) return
      
      try {
        const response = await fetch(`/api/v1/incidents/${incidentId}`)
        if (response.ok) {
          const data = await response.json()
          const decisionLogs = data.decision_logs || []
          
          // Find dispatch action
          const dispatchLog = decisionLogs.find((log: any) => 
            log.actionType === 'dispatch' && log.modelMeta?.service === 'elevenlabs'
          )
          
          if (dispatchLog) {
            const dispatchResult = dispatchLog.details?.dispatch_result || dispatchLog.details?.callResult
            const status = dispatchResult?.mock === true || dispatchResult?.status === 'mock_dispatched' ? 'mocked' : 'real'
            setProofData(prev => ({ ...prev, elevenlabsStatus: status }))
          }
        }
      } catch (error) {
        console.error('Failed to check ElevenLabs status:', error)
      }
    }
    
    checkElevenLabsStatus()
  }, [incidentId])

  return (
    <>
      {/* Toggle Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          position: 'fixed',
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
          transition: 'all 0.2s ease'
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = 'translateY(-2px)'
          e.currentTarget.style.boxShadow = '0 -4px 12px rgba(0, 0, 0, 0.3)'
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = 'translateY(0)'
          e.currentTarget.style.boxShadow = '0 -2px 8px rgba(0, 0, 0, 0.2)'
        }}
      >
        <span>🔬</span>
        <span>Demo Proof</span>
        <span style={{ fontSize: '0.75rem', opacity: 0.8 }}>
          {isOpen ? '▼' : '▲'}
        </span>
      </button>

      {/* Drawer */}
      {isOpen && (
        <div
          style={{
            position: 'fixed',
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
            flexDirection: 'column',
            overflow: 'hidden'
          }}
        >
          {/* Header */}
          <div
            style={{
              padding: '1rem 1.5rem',
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              color: 'white',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center'
            }}
          >
            <h3 style={{
              margin: 0,
              fontSize: '1rem',
              fontWeight: 600
            }}>
              🔬 Demo Proof
            </h3>
            <button
              onClick={() => setIsOpen(false)}
              style={{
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
                lineHeight: 1
              }}
            >
              ×
            </button>
          </div>

          {/* Content */}
          <div
            style={{
              padding: '1.5rem',
              overflowY: 'auto',
              flex: 1
            }}
          >
            {!bundle && !proofData.lastAILatency ? (
              <div style={{
                textAlign: 'center',
                color: '#666',
                padding: '2rem 0',
                fontSize: '0.9rem'
              }}>
                No AI run data available yet.
                <br />
                <span style={{ fontSize: '0.8rem', opacity: 0.7 }}>
                  Select an incident with a decision bundle to see proof.
                </span>
              </div>
            ) : (
              <>
                {/* Last AI Run Latency */}
                {proofData.lastAILatency !== undefined && (
                  <div style={{ marginBottom: '1.5rem' }}>
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      marginBottom: '0.5rem',
                      fontWeight: 600,
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px'
                    }}>
                      Last AI Run Latency
                    </div>
                    <div style={{
                      padding: '0.75rem',
                      background: '#f9fafb',
                      borderRadius: '6px',
                      borderLeft: '3px solid #667eea'
                    }}>
                      <div style={{
                        fontSize: '1.5rem',
                        fontWeight: 700,
                        color: '#667eea',
                        marginBottom: '0.25rem'
                      }}>
                        {proofData.lastAILatency.toFixed(0)}ms
                      </div>
                      <div style={{
                        fontSize: '0.75rem',
                        color: '#999'
                      }}>
                        {proofData.lastAILatency < 1000 ? 'Fast' : proofData.lastAILatency < 3000 ? 'Moderate' : 'Slow'}
                      </div>
                    </div>
                  </div>
                )}

                {/* Models Used */}
                {proofData.modelsUsed && proofData.modelsUsed.length > 0 && (
                  <div style={{ marginBottom: '1.5rem' }}>
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      marginBottom: '0.5rem',
                      fontWeight: 600,
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px'
                    }}>
                      Models Used
                    </div>
                    <div style={{
                      display: 'flex',
                      flexWrap: 'wrap',
                      gap: '0.5rem'
                    }}>
                      {proofData.modelsUsed.map((model, idx) => (
                        <div
                          key={idx}
                          style={{
                            padding: '0.5rem 0.75rem',
                            background: model.includes('gemini') || model.includes('Gemini')
                              ? '#e8f5e9'
                              : model.includes('fallback')
                              ? '#fff3e0'
                              : '#e3f2fd',
                            color: model.includes('gemini') || model.includes('Gemini')
                              ? '#2e7d32'
                              : model.includes('fallback')
                              ? '#e65100'
                              : '#1565c0',
                            borderRadius: '6px',
                            fontSize: '0.8rem',
                            fontWeight: 600,
                            border: `1px solid ${
                              model.includes('gemini') || model.includes('Gemini')
                                ? '#4caf50'
                                : model.includes('fallback')
                                ? '#ff9800'
                                : '#2196f3'
                            }`
                          }}
                        >
                          {model}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Consensus Result */}
                {proofData.consensusResult && (
                  <div style={{ marginBottom: '1.5rem' }}>
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      marginBottom: '0.5rem',
                      fontWeight: 600,
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px'
                    }}>
                      Consensus Result
                    </div>
                    <div style={{
                      padding: '0.75rem',
                      background: proofData.consensusResult.modelsAgree ? '#e8f5e9' : '#fff3e0',
                      borderRadius: '6px',
                      borderLeft: `3px solid ${proofData.consensusResult.modelsAgree ? '#4caf50' : '#ff9800'}`
                    }}>
                      <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        marginBottom: '0.75rem'
                      }}>
                        <span style={{
                          fontSize: '1rem',
                          fontWeight: 700,
                          color: proofData.consensusResult.modelsAgree ? '#2e7d32' : '#e65100'
                        }}>
                          {proofData.consensusResult.modelsAgree ? '✓' : '⚠'}
                        </span>
                        <span style={{
                          fontSize: '0.9rem',
                          fontWeight: 600,
                          color: proofData.consensusResult.modelsAgree ? '#2e7d32' : '#e65100'
                        }}>
                          {proofData.consensusResult.modelsAgree ? 'Models Agree' : 'Models Disagree'}
                        </span>
                      </div>
                      {proofData.consensusResult.votes && proofData.consensusResult.votes.length > 0 && (
                        <div style={{
                          fontSize: '0.8rem',
                          color: '#666',
                          marginTop: '0.5rem'
                        }}>
                          <strong>Votes:</strong> {proofData.consensusResult.votes.length} model(s)
                          <div style={{
                            marginTop: '0.5rem',
                            paddingLeft: '0.5rem',
                            borderLeft: '2px solid #e0e0e0'
                          }}>
                            {proofData.consensusResult.votes.map((vote, idx) => (
                              <div key={idx} style={{ marginBottom: '0.25rem' }}>
                                <span style={{ fontWeight: 600 }}>{vote.model}:</span>{' '}
                                <span>{vote.vote.replace('_', ' ')}</span>
                                {' '}({Math.round(vote.confidence * 100)}%)
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Solana Status */}
                {proofData.solanaStatus && (
                  <div style={{ marginBottom: '1.5rem' }}>
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      marginBottom: '0.5rem',
                      fontWeight: 600,
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px'
                    }}>
                      Solana Action
                    </div>
                    <div style={{
                      padding: '0.75rem',
                      background: proofData.solanaStatus === 'real' ? '#e8f5e9' : '#fff3e0',
                      borderRadius: '6px',
                      borderLeft: `3px solid ${proofData.solanaStatus === 'real' ? '#4caf50' : '#ff9800'}`,
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem'
                    }}>
                      <span style={{
                        fontSize: '1rem',
                        fontWeight: 700,
                        color: proofData.solanaStatus === 'real' ? '#2e7d32' : '#e65100'
                      }}>
                        {proofData.solanaStatus === 'real' ? '✓' : '⚠'}
                      </span>
                      <span style={{
                        fontSize: '0.9rem',
                        fontWeight: 600,
                        color: proofData.solanaStatus === 'real' ? '#2e7d32' : '#e65100'
                      }}>
                        {proofData.solanaStatus === 'real' ? 'Real Transaction' : 'Mocked Transaction'}
                      </span>
                    </div>
                  </div>
                )}

                {/* ElevenLabs Status */}
                {proofData.elevenlabsStatus && (
                  <div style={{ marginBottom: '1.5rem' }}>
                    <div style={{
                      fontSize: '0.75rem',
                      color: '#666',
                      marginBottom: '0.5rem',
                      fontWeight: 600,
                      textTransform: 'uppercase',
                      letterSpacing: '0.5px'
                    }}>
                      ElevenLabs Dispatch
                    </div>
                    <div style={{
                      padding: '0.75rem',
                      background: proofData.elevenlabsStatus === 'real' ? '#e8f5e9' : '#fff3e0',
                      borderRadius: '6px',
                      borderLeft: `3px solid ${proofData.elevenlabsStatus === 'real' ? '#4caf50' : '#ff9800'}`,
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem'
                    }}>
                      <span style={{
                        fontSize: '1rem',
                        fontWeight: 700,
                        color: proofData.elevenlabsStatus === 'real' ? '#2e7d32' : '#e65100'
                      }}>
                        {proofData.elevenlabsStatus === 'real' ? '✓' : '⚠'}
                      </span>
                      <span style={{
                        fontSize: '0.9rem',
                        fontWeight: 600,
                        color: proofData.elevenlabsStatus === 'real' ? '#2e7d32' : '#e65100'
                      }}>
                        {proofData.elevenlabsStatus === 'real' ? 'Real Call' : 'Mocked Call'}
                      </span>
                    </div>
                  </div>
                )}

                {/* Last Update */}
                {proofData.lastUpdate && (
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#999',
                    textAlign: 'center',
                    paddingTop: '1rem',
                    borderTop: '1px solid #e5e7eb'
                  }}>
                    Last updated: {new Date(proofData.lastUpdate).toLocaleString()}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}
    </>
  )
}

