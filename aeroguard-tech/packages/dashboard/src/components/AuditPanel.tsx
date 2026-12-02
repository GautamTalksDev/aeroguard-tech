import React, { useState, useEffect, useCallback } from 'react'
import axios, { AxiosError } from 'axios'

interface Actor {
  actor_id: string
  actor_type: string
}

interface SolanaTransaction {
  tx_signature: string
  status: string
  block_time?: number
}

interface AuditRecord {
  audit_id: string
  timestamp: string
  action_type: string
  actor: Actor
  solana_transaction?: SolanaTransaction
  rationale?: string
  metadata?: Record<string, unknown>
}

interface ApiResponse {
  records: AuditRecord[]
}

const AUDIT_REFRESH_INTERVAL = 5000
const AUDIT_RECORDS_LIMIT = 20
const ACTOR_ID_DISPLAY_LENGTH = 20

const ACTION_COLOR_MAP: Record<string, string> = {
  investigate: '#4CAF50',
  ignore: '#9E9E9E',
  escalate: '#f44336',
  freeze_flow: '#FF9800',
  deny_flow: '#f44336',
}

const DEFAULT_ACTION_COLOR = '#667eea'

function AuditPanel(): React.ReactElement {
  const [auditRecords, setAuditRecords] = useState<AuditRecord[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [selectedRecord, setSelectedRecord] = useState<AuditRecord | null>(null)
  const [error, setError] = useState<string | null>(null)

  const loadAuditRecords = useCallback(async () => {
    setIsLoading(true)
    setError(null)
    try {
      const response = await axios.get<ApiResponse>(
        `/api/v1/audit/records?limit=${AUDIT_RECORDS_LIMIT}`
      )
      setAuditRecords(response.data.records || [])
    } catch (err) {
      const axiosError = err as AxiosError
      setError(
        axiosError.message || 'Failed to load audit records'
      )
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAuditRecords()

    const interval = setInterval(loadAuditRecords, AUDIT_REFRESH_INTERVAL)
    return () => clearInterval(interval)
  }, [loadAuditRecords])

  const getActionColor = (actionType: string): string => {
    return ACTION_COLOR_MAP[actionType] || DEFAULT_ACTION_COLOR
  }

  const formatTimestamp = (timestamp: string): string => {
    try {
      return new Date(timestamp).toLocaleString()
    } catch {
      return timestamp
    }
  }

  const formatActionType = (actionType: string): string => {
    return actionType.replace(/_/g, ' ')
  }

  const handleRecordSelect = (record: AuditRecord): void => {
    setSelectedRecord(record)
  }

  const handleCloseDetail = (): void => {
    setSelectedRecord(null)
  }

  return (
    <div style={{ padding: '1rem' }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1rem',
        }}
      >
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
            opacity: isLoading ? 0.6 : 1,
          }}
          aria-label="Refresh audit records"
        >
          {isLoading ? 'Loading...' : '🔄 Refresh'}
        </button>
      </div>

      {error && (
        <div
          style={{
            padding: '1rem',
            marginBottom: '1rem',
            background: '#ffebee',
            border: '1px solid #ef5350',
            borderRadius: '8px',
            color: '#c62828',
            fontSize: '0.9rem',
          }}
          role="alert"
        >
          {error}
        </div>
      )}

      {auditRecords.length === 0 ? (
        <div
          style={{
            padding: '2rem',
            textAlign: 'center',
            background: '#fff',
            borderRadius: '8px',
            color: '#999',
          }}
        >
          No audit records yet
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {auditRecords.map((record) => (
            <div
              key={record.audit_id}
              onClick={() => handleRecordSelect(record)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  handleRecordSelect(record)
                }
              }}
              style={{
                background: '#fff',
                padding: '1rem',
                borderRadius: '8px',
                border:
                  selectedRecord?.audit_id === record.audit_id
                    ? '2px solid #667eea'
                    : '1px solid #ddd',
                cursor: 'pointer',
                transition: 'all 0.3s',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'start',
                }}
              >
                <div style={{ flex: 1 }}>
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      marginBottom: '0.5rem',
                    }}
                  >
                    <span
                      style={{
                        padding: '0.25rem 0.75rem',
                        background: getActionColor(record.action_type),
                        color: 'white',
                        borderRadius: '12px',
                        fontSize: '0.75rem',
                        fontWeight: '600',
                        textTransform: 'uppercase',
                      }}
                    >
                      {formatActionType(record.action_type)}
                    </span>
                    <span style={{ fontSize: '0.85rem', color: '#999' }}>
                      {formatTimestamp(record.timestamp)}
                    </span>
                  </div>

                  {record.rationale && (
                    <div
                      style={{
                        fontSize: '0.9rem',
                        color: '#333',
                        marginBottom: '0.5rem',
                        fontStyle: 'italic',
                      }}
                    >
                      "{record.rationale}"
                    </div>
                  )}

                  <div style={{ fontSize: '0.85rem', color: '#666' }}>
                    Actor: {record.actor.actor_id.substring(0, ACTOR_ID_DISPLAY_LENGTH)}...
                  </div>

                  {record.solana_transaction && (
                    <div
                      style={{
                        marginTop: '0.5rem',
                        padding: '0.5rem',
                        background: '#f5f5f5',
                        borderRadius: '6px',
                        fontSize: '0.8rem',
                        fontFamily: 'monospace',
                      }}
                    >
                      <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                        Solana Transaction:
                      </div>
                      <div style={{ color: '#667eea', wordBreak: 'break-all' }
