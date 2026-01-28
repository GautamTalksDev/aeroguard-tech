import React, { useState, useMemo } from 'react'
import { DecisionLogEntry } from '../../types/soc'

interface DecisionLogViewerProps {
  logEntries: DecisionLogEntry[]
  incidentId?: string
}

export default function DecisionLogViewer({ logEntries, incidentId }: DecisionLogViewerProps) {
  const [filter, setFilter] = useState<'all' | 'system' | 'analyst' | 'ai_orchestrator'>('all')
  const [searchTerm, setSearchTerm] = useState('')
  const [expandedEntries, setExpandedEntries] = useState<Set<string>>(new Set())

  const filteredEntries = useMemo(() => {
    let filtered = logEntries

    // Filter by actor type
    if (filter !== 'all') {
      filtered = filtered.filter(entry => entry.actor.actor_type === filter)
    }

    // Filter by search term
    if (searchTerm) {
      const term = searchTerm.toLowerCase()
      filtered = filtered.filter(entry =>
        entry.reasoning.toLowerCase().includes(term) ||
        entry.decision.toLowerCase().includes(term) ||
        entry.actor.actor_id.toLowerCase().includes(term)
      )
    }

    return filtered
  }, [logEntries, filter, searchTerm])

  const toggleExpand = (logId: string) => {
    const newExpanded = new Set(expandedEntries)
    if (newExpanded.has(logId)) {
      newExpanded.delete(logId)
    } else {
      newExpanded.add(logId)
    }
    setExpandedEntries(newExpanded)
  }

  const formatTimestamp = (timestamp: string) => {
    try {
      const date = new Date(timestamp)
      return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      })
    } catch {
      return timestamp
    }
  }

  const getDecisionColor = (decision: string) => {
    switch (decision) {
      case 'dispatch':
        return '#2196F3'
      case 'freeze':
        return '#FF9800'
      case 'request_evidence':
      case 'request_more_evidence':
        return '#9E9E9E'
      case 'escalate':
        return '#F44336'
      case 'monitor':
        return '#4CAF50'
      case 'ai_inference':
        return '#9C27B0'
      default:
        return '#666'
    }
  }

  const getActorColor = (actorType: string) => {
    switch (actorType) {
      case 'system':
        return '#2196F3'
      case 'analyst':
        return '#4CAF50'
      case 'ai_orchestrator':
        return '#9C27B0'
      default:
        return '#666'
    }
  }

  // Extract model info and hashes from metadata
  const getModelInfo = (entry: DecisionLogEntry) => {
    const meta = entry.metadata || {}
    const modelMeta = meta.modelMeta || {}
    return {
      model: modelMeta.model || modelMeta.service || 'Unknown',
      modelsUsed: modelMeta.models_used || [],
      promptVersion: modelMeta.prompt_version,
      inputHash: meta.input_hash,
      outputHash: meta.output_hash,
      txId: modelMeta.tx_id,
      status: modelMeta.status
    }
  }

  return (
    <div style={{
      padding: '1rem',
      background: 'white',
      borderRadius: '12px',
      border: '1px solid #e5e7eb',
      boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)'
    }}>
      <h4 style={{
        margin: '0 0 1rem 0',
        fontSize: 'var(--font-size-lg)',
        fontWeight: '600',
        color: '#1a1a1a'
      }}>
        📋 Decision Log ({filteredEntries.length})
      </h4>

      {/* Filters */}
      <div style={{
        marginBottom: '1rem',
        display: 'flex',
        gap: '0.5rem',
        flexWrap: 'wrap',
        alignItems: 'center'
      }}>
        <input
          type="text"
          placeholder="Search log entries..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          style={{
            flex: 1,
            minWidth: '200px',
            padding: '0.5rem',
            border: '1px solid #ddd',
            borderRadius: '6px',
            fontSize: '0.9rem'
          }}
        />
        <div style={{ display: 'flex', gap: '0.25rem' }}>
          {(['all', 'system', 'analyst', 'ai_orchestrator'] as const).map((filterType) => (
            <button
              key={filterType}
              onClick={() => setFilter(filterType)}
              style={{
                padding: '0.5rem 1rem',
                background: filter === filterType ? '#667eea' : '#f0f0f0',
                color: filter === filterType ? 'white' : 'black',
                border: 'none',
                borderRadius: '6px',
                fontSize: '0.85rem',
                cursor: 'pointer',
                textTransform: 'capitalize'
              }}
            >
              {filterType.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Timeline */}
      <div style={{ position: 'relative' }}>
        {filteredEntries.length === 0 ? (
          <div style={{
            padding: '2rem',
            textAlign: 'center',
            color: '#666'
          }}>
            No log entries found
          </div>
        ) : (
          filteredEntries.map((entry, index) => {
            const isExpanded = expandedEntries.has(entry.log_id)
            const isLast = index === filteredEntries.length - 1
            const modelInfo = getModelInfo(entry)

            return (
              <div
                key={entry.log_id}
                style={{
                  position: 'relative',
                  paddingLeft: '2rem',
                  marginBottom: '1rem',
                  paddingBottom: isLast ? 0 : '1rem'
                }}
              >
                {/* Timeline line */}
                {!isLast && (
                  <div
                    style={{
                      position: 'absolute',
                      left: '7px',
                      top: '24px',
                      bottom: '-1rem',
                      width: '2px',
                      background: '#e0e0e0'
                    }}
                  />
                )}

                {/* Timeline dot */}
                <div
                  style={{
                    position: 'absolute',
                    left: 0,
                    top: '4px',
                    width: '16px',
                    height: '16px',
                    borderRadius: '50%',
                    background: getDecisionColor(entry.decision),
                    border: '3px solid white',
                    boxShadow: '0 0 0 2px ' + getDecisionColor(entry.decision),
                    zIndex: 1
                  }}
                />

                {/* Entry content */}
                <div
                  style={{
                    background: 'white',
                    border: '1px solid #e0e0e0',
                    borderRadius: '8px',
                    padding: '1rem',
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                    boxShadow: isExpanded ? '0 2px 8px rgba(0,0,0,0.1)' : 'none'
                  }}
                  onClick={() => toggleExpand(entry.log_id)}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.borderColor = '#667eea'
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.borderColor = '#e0e0e0'
                  }}
                >
                  {/* Header */}
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    marginBottom: '0.5rem'
                  }}>
                    <div style={{ flex: 1 }}>
                      <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        marginBottom: '0.25rem',
                        flexWrap: 'wrap'
                      }}>
                        <span
                          style={{
                            padding: '0.25rem 0.75rem',
                            borderRadius: '12px',
                            background: getDecisionColor(entry.decision),
                            color: 'white',
                            fontSize: '0.75rem',
                            fontWeight: 600,
                            textTransform: 'uppercase'
                          }}
                        >
                          {entry.decision.replace('_', ' ')}
                        </span>
                        <span
                          style={{
                            padding: '0.25rem 0.75rem',
                            borderRadius: '12px',
                            background: getActorColor(entry.actor.actor_type),
                            color: 'white',
                            fontSize: '0.75rem',
                            fontWeight: 600,
                            textTransform: 'capitalize'
                          }}
                        >
                          {entry.actor.actor_type.replace('_', ' ')}
                        </span>
                        {modelInfo.model && modelInfo.model !== 'Unknown' && (
                          <span
                            style={{
                              padding: '0.25rem 0.75rem',
                              borderRadius: '12px',
                              background: '#f3e5f5',
                              color: '#7b1fa2',
                              fontSize: '0.75rem',
                              fontWeight: 600
                            }}
                          >
                            {modelInfo.model}
                          </span>
                        )}
                      </div>
                      <div style={{
                        fontSize: '0.85rem',
                        color: '#666'
                      }}>
                        {formatTimestamp(entry.timestamp)}
                      </div>
                    </div>
                    {entry.confidence !== undefined && (
                      <div style={{
                        padding: '0.25rem 0.75rem',
                        background: '#f0f0f0',
                        borderRadius: '12px',
                        fontSize: '0.75rem',
                        fontWeight: 600
                      }}>
                        {Math.round(entry.confidence * 100)}%
                      </div>
                    )}
                  </div>

                  {/* Reasoning (always visible, truncated if not expanded) */}
                  <div style={{
                    fontSize: '0.9rem',
                    color: '#333',
                    lineHeight: '1.5',
                    marginTop: '0.5rem'
                  }}>
                    {isExpanded || entry.reasoning.length < 150
                      ? entry.reasoning
                      : entry.reasoning.substring(0, 150) + '...'}
                  </div>

                  {/* Expanded details */}
                  {isExpanded && (
                    <div style={{
                      marginTop: '1rem',
                      paddingTop: '1rem',
                      borderTop: '1px solid #e0e0e0'
                    }}>
                      <div style={{
                        fontSize: '0.85rem',
                        color: '#666',
                        marginBottom: '0.5rem'
                      }}>
                        <strong>Actor ID:</strong> {entry.actor.actor_id}
                      </div>
                      {entry.actor.wallet_address && (
                        <div style={{
                          fontSize: '0.85rem',
                          color: '#666',
                          marginBottom: '0.5rem'
                        }}>
                          <strong>Wallet:</strong> {entry.actor.wallet_address}
                        </div>
                      )}
                      
                      {/* Model Information (Collapsible) */}
                      {(modelInfo.model !== 'Unknown' || modelInfo.modelsUsed.length > 0 || modelInfo.promptVersion) && (
                        <div style={{
                          marginTop: '0.75rem',
                          padding: '0.75rem',
                          background: '#f9fafb',
                          borderRadius: '6px',
                          fontSize: '0.85rem'
                        }}>
                          <div style={{
                            fontWeight: 600,
                            marginBottom: '0.5rem',
                            color: '#333'
                          }}>
                            Model Information
                          </div>
                          {modelInfo.model !== 'Unknown' && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Model:</strong> {modelInfo.model}
                            </div>
                          )}
                          {modelInfo.modelsUsed.length > 0 && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Models Used:</strong> {modelInfo.modelsUsed.join(', ')}
                            </div>
                          )}
                          {modelInfo.promptVersion && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Prompt Version:</strong> {modelInfo.promptVersion}
                            </div>
                          )}
                          {modelInfo.txId && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Transaction ID:</strong> <code style={{
                                fontSize: '0.75rem',
                                background: '#e0e0e0',
                                padding: '0.2rem 0.4rem',
                                borderRadius: '4px'
                              }}>{modelInfo.txId}</code>
                            </div>
                          )}
                          {modelInfo.status && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Status:</strong> {modelInfo.status}
                            </div>
                          )}
                        </div>
                      )}
                      
                      {/* Hashes (Collapsible) */}
                      {(modelInfo.inputHash || modelInfo.outputHash) && (
                        <div style={{
                          marginTop: '0.75rem',
                          padding: '0.75rem',
                          background: '#f9fafb',
                          borderRadius: '6px',
                          fontSize: '0.85rem'
                        }}>
                          <div style={{
                            fontWeight: 600,
                            marginBottom: '0.5rem',
                            color: '#333'
                          }}>
                            Hashes
                          </div>
                          {modelInfo.inputHash && (
                            <div style={{ marginBottom: '0.25rem', color: '#666' }}>
                              <strong>Input Hash:</strong> <code style={{
                                fontSize: '0.75rem',
                                background: '#e0e0e0',
                                padding: '0.2rem 0.4rem',
                                borderRadius: '4px',
                                fontFamily: 'monospace',
                                wordBreak: 'break-all'
                              }}>{modelInfo.inputHash}</code>
                            </div>
                          )}
                          {modelInfo.outputHash && (
                            <div style={{ color: '#666' }}>
                              <strong>Output Hash:</strong> <code style={{
                                fontSize: '0.75rem',
                                background: '#e0e0e0',
                                padding: '0.2rem 0.4rem',
                                borderRadius: '4px',
                                fontFamily: 'monospace',
                                wordBreak: 'break-all'
                              }}>{modelInfo.outputHash}</code>
                            </div>
                          )}
                        </div>
                      )}
                      
                      {/* Full Metadata */}
                      {entry.metadata && Object.keys(entry.metadata).length > 0 && (
                        <div style={{ marginTop: '0.75rem' }}>
                          <div style={{
                            fontSize: '0.85rem',
                            color: '#666',
                            marginBottom: '0.25rem',
                            fontWeight: 600
                          }}>
                            Full Metadata:
                          </div>
                          <pre style={{
                            fontSize: '0.75rem',
                            background: '#f5f5f5',
                            padding: '0.5rem',
                            borderRadius: '4px',
                            overflow: 'auto',
                            maxHeight: '200px',
                            margin: 0
                          }}>
                            {JSON.stringify(entry.metadata, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Expand/Collapse indicator */}
                  <div style={{
                    marginTop: '0.5rem',
                    fontSize: '0.75rem',
                    color: '#667eea',
                    textAlign: 'right'
                  }}>
                    {isExpanded ? '▼ Collapse' : '▶ Expand'}
                  </div>
                </div>
              </div>
            )
          })
        )}
      </div>
    </div>
  )
}
