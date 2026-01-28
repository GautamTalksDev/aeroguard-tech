import React, { useState, useEffect } from 'react'
import axios from 'axios'

interface AuditRecord {
  audit_id: string
  timestamp: string
  action_type: string
  actor: {
    actor_id: string
    actor_type: string
  }
  solana_transaction?: {
    tx_signature: string
    status: string
    block_time?: number
  }
  rationale?: string
  metadata?: any
}

function AuditPanel() {
  const [auditRecords, setAuditRecords] = useState<AuditRecord[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [selectedRecord, setSelectedRecord] = useState<AuditRecord | null>(null)

  useEffect(() => {
    loadAuditRecords()
    
    // Refresh every 5 seconds
    const interval = setInterval(loadAuditRecords, 5000)
    return () => clearInterval(interval)
  }, [])

  const loadAuditRecords = async () => {
    setIsLoading(true)
    try {
      const response = await axios.get('/api/v1/audit/records?limit=20')
      setAuditRecords(response.data.records || [])
    } catch (error: any) {
      console.error('Failed to load audit records:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const getActionColor = (actionType: string) => {
    switch (actionType) {
      case 'investigate':
        return '#4CAF50'
      case 'ignore':
        return '#9E9E9E'
      case 'escalate':
        return '#f44336'
      case 'freeze_flow':
        return '#FF9800'
      case 'deny_flow':
        return '#f44336'
      default:
        return '#667eea'
    }
  }

  const formatTimestamp = (timestamp: string) => {
    try {
      return new Date(timestamp).toLocaleString()
    } catch {
      return timestamp
    }
  }

  return (
    <div style={{ padding: '1rem' }}>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '1rem'
      }}>
        <h3 style={{ color: '#333' }}>📋 Audit Trail</h3>
        <button
          onClick={loadAuditRecords}
          disabled={isLoading}
          style={{
            padding: '0.5rem 1rem',
            background: '#667eea',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: isLoading ? 'not-allowed' : 'pointer',
            fontSize: '0.85rem',
            opacity: isLoading ? 0.6 : 1
          }}
        >
          {isLoading ? 'Loading...' : '🔄 Refresh'}
        </button>
      </div>

      {auditRecords.length === 0 ? (
        <div style={{
          padding: '2rem',
          textAlign: 'center',
          background: '#fff',
          borderRadius: '8px',
          color: '#999'
        }}>
          No audit records yet
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {auditRecords.map((record) => (
            <div
              key={record.audit_id}
              onClick={() => setSelectedRecord(record)}
              style={{
                background: '#fff',
                padding: '1rem',
                borderRadius: '8px',
                border: selectedRecord?.audit_id === record.audit_id
                  ? '2px solid #667eea'
                  : '1px solid #ddd',
                cursor: 'pointer',
                transition: 'all 0.3s'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                <div style={{ flex: 1 }}>
                  <div style={{ 
                    display: 'flex', 
                    alignItems: 'center',
                    gap: '0.5rem',
                    marginBottom: '0.5rem'
                  }}>
                    <span style={{
                      padding: '0.25rem 0.75rem',
                      background: getActionColor(record.action_type),
                      color: 'white',
                      borderRadius: '12px',
                      fontSize: '0.75rem',
                      fontWeight: '600',
                      textTransform: 'uppercase'
                    }}>
                      {record.action_type.replace('_', ' ')}
                    </span>
                    <span style={{ fontSize: '0.85rem', color: '#999' }}>
                      {formatTimestamp(record.timestamp)}
                    </span>
                  </div>

                  {record.rationale && (
                    <div style={{
                      fontSize: '0.9rem',
                      color: '#333',
                      marginBottom: '0.5rem',
                      fontStyle: 'italic'
                    }}>
                      "{record.rationale}"
                    </div>
                  )}

                  <div style={{ fontSize: '0.85rem', color: '#666' }}>
                    Actor: {record.actor.actor_id.substring(0, 20)}...
                  </div>

                  {record.solana_transaction && (
                    <div style={{
                      marginTop: '0.5rem',
                      padding: '0.5rem',
                      background: '#f5f5f5',
                      borderRadius: '6px',
                      fontSize: '0.8rem',
                      fontFamily: 'monospace'
                    }}>
                      <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                        Solana Transaction:
                      </div>
                      <div style={{ color: '#667eea', wordBreak: 'break-all' }}>
                        {record.solana_transaction.tx_signature}
                      </div>
                      <div style={{ color: '#999', marginTop: '0.25rem' }}>
                        Status: {record.solana_transaction.status}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Detail View */}
      {selectedRecord && (
        <div style={{
          position: 'fixed',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          background: 'white',
          padding: '2rem',
          borderRadius: '12px',
          boxShadow: '0 10px 40px rgba(0,0,0,0.2)',
          maxWidth: '600px',
          width: '90%',
          maxHeight: '80vh',
          overflow: 'auto',
          zIndex: 1000
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '1rem'
          }}>
            <h3 style={{ color: '#333' }}>Audit Record Details</h3>
            <button
              onClick={() => setSelectedRecord(null)}
              style={{
                background: '#f5f5f5',
                border: 'none',
                borderRadius: '50%',
                width: '32px',
                height: '32px',
                cursor: 'pointer',
                fontSize: '1.2rem'
              }}
            >
              ×
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div>
              <strong>Action Type:</strong> {selectedRecord.action_type}
            </div>
            <div>
              <strong>Timestamp:</strong> {formatTimestamp(selectedRecord.timestamp)}
            </div>
            <div>
              <strong>Actor:</strong> {selectedRecord.actor.actor_id}
            </div>
            {selectedRecord.rationale && (
              <div>
                <strong>Rationale:</strong>
                <div style={{
                  marginTop: '0.5rem',
                  padding: '0.75rem',
                  background: '#f5f5f5',
                  borderRadius: '6px',
                  fontStyle: 'italic'
                }}>
                  {selectedRecord.rationale}
                </div>
              </div>
            )}
            {selectedRecord.solana_transaction && (
              <div>
                <strong>Solana Transaction:</strong>
                <div style={{
                  marginTop: '0.5rem',
                  padding: '0.75rem',
                  background: '#f5f5f5',
                  borderRadius: '6px',
                  fontFamily: 'monospace',
                  fontSize: '0.85rem',
                  wordBreak: 'break-all'
                }}>
                  <div><strong>Signature:</strong> {selectedRecord.solana_transaction.tx_signature}</div>
                  <div><strong>Status:</strong> {selectedRecord.solana_transaction.status}</div>
                  {selectedRecord.solana_transaction.block_time && (
                    <div><strong>Block Time:</strong> {selectedRecord.solana_transaction.block_time}</div>
                  )}
                </div>
              </div>
            )}
            {selectedRecord.metadata && (
              <div>
                <strong>Metadata:</strong>
                <pre style={{
                  marginTop: '0.5rem',
                  padding: '0.75rem',
                  background: '#f5f5f5',
                  borderRadius: '6px',
                  fontSize: '0.85rem',
                  overflow: 'auto'
                }}>
                  {JSON.stringify(selectedRecord.metadata, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Overlay */}
      {selectedRecord && (
        <div
          onClick={() => setSelectedRecord(null)}
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(0,0,0,0.5)',
            zIndex: 999
          }}
        />
      )}
    </div>
  )
}

export default AuditPanel

