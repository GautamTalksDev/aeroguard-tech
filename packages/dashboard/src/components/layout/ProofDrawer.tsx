import React, { useState, useEffect, useRef } from 'react'
import { useWebSocket } from '@/hooks/useWebSocket'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ChevronUp, ChevronDown, Activity, Zap, Server, Brain, Clock, CheckCircle2, XCircle, AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'
import axios from 'axios'

interface ProofDrawerProps {
  mode: 'live' | 'demo'
}

interface SystemMetrics {
  apiLatency: number | null
  lastModel: string | null
  lastInferenceLatency: number | null
  solanaStatus: 'mocked' | 'real' | 'unknown'
  elevenLabsStatus: 'mocked' | 'real' | 'unknown'
}

export default function ProofDrawer({ mode }: ProofDrawerProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [apiLatency, setApiLatency] = useState<number | null>(null)
  const [lastModel, setLastModel] = useState<string | null>(null)
  const [lastInferenceLatency, setLastInferenceLatency] = useState<number | null>(null)
  const [solanaStatus, setSolanaStatus] = useState<'mocked' | 'real' | 'unknown'>('unknown')
  const [elevenLabsStatus, setElevenLabsStatus] = useState<'mocked' | 'real' | 'unknown'>('unknown')
  const latencyCheckInterval = useRef<NodeJS.Timeout>()

  const { isConnected, mode: wsMode, reconnectAttempts, maxAttemptsReached } = useWebSocket()

  // Check API latency periodically
  useEffect(() => {
    const checkLatency = async () => {
      try {
        const start = performance.now()
        const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
        const isDev = import.meta.env.DEV
        const baseUrl = isDev ? `${protocol}//localhost:8000` : window.location.origin
        
        await fetch(`${baseUrl}/api/v1/health`, {
          method: 'GET',
          signal: AbortSignal.timeout(5000),
        })
        
        const latency = Math.round(performance.now() - start)
        setApiLatency(latency)
      } catch (error) {
        setApiLatency(null)
      }
    }

    // Initial check
    checkLatency()

    // Check every 10 seconds
    latencyCheckInterval.current = setInterval(checkLatency, 10000)

    return () => {
      if (latencyCheckInterval.current) {
        clearInterval(latencyCheckInterval.current)
      }
    }
  }, [])

  // Fetch last decision bundle to get model info
  useEffect(() => {
    const fetchLastBundle = async () => {
      try {
        const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
        const isDev = import.meta.env.DEV
        const baseUrl = isDev ? `${protocol}//localhost:8000` : window.location.origin
        
        // Try to get the most recent decision bundle
        // First try to get bundles for a specific incident, then fall back to all bundles
        let response
        try {
          // Try getting bundles for any recent incident first
          const incidentsResponse = await axios.get(`${baseUrl}/api/v1/incidents`, {
            params: { limit: 1 },
            timeout: 3000
          })
          if (incidentsResponse.data?.incidents?.length > 0) {
            const incidentId = incidentsResponse.data.incidents[0].incident_id || incidentsResponse.data.incidents[0].id
            const bundlesResponse = await axios.get(`${baseUrl}/api/v1/decision-bundles/incident/${incidentId}`, {
              params: { limit: 1 },
              timeout: 3000
            })
            if (bundlesResponse.data?.bundles?.length > 0) {
              response = bundlesResponse
            }
          }
        } catch {
          // Fall through to general bundles endpoint
        }
        
        // If no response from incident-specific endpoint, skip general endpoint
        // (it may not exist - we'll just use demo defaults if needed)
        if (!response && mode === 'demo') {
          // In demo mode, use defaults
          setLastModel('Gemini')
          setLastInferenceLatency(250)
          return
        }

        if (response.data?.bundles && response.data.bundles.length > 0) {
          const bundle = response.data.bundles[0]
          if (bundle.meta) {
            const models = bundle.meta.models_used || []
            if (models.length > 0) {
              // Extract model name (e.g., "gemini-pro" -> "Gemini", "gpt-4" -> "GPT-4")
              const modelName = models[0].toLowerCase()
              if (modelName.includes('gemini')) {
                setLastModel('Gemini')
              } else if (modelName.includes('gpt') || modelName.includes('openai')) {
                setLastModel('OpenAI')
              } else if (modelName.includes('claude')) {
                setLastModel('Claude')
              } else if (modelName.includes('openrouter')) {
                setLastModel('OpenRouter')
              } else {
                setLastModel(models[0])
              }
            }
            if (bundle.meta.latency_ms !== undefined) {
              setLastInferenceLatency(bundle.meta.latency_ms)
            }
          }
        }
      } catch (error) {
        // Silent error - API might not be available
        // In demo mode, use defaults
        if (mode === 'demo') {
          setLastModel('Gemini')
          setLastInferenceLatency(250)
        }
      }
    }

    if (mode === 'live') {
      fetchLastBundle()
      // Refresh every 30 seconds
      const interval = setInterval(fetchLastBundle, 30000)
      return () => clearInterval(interval)
    } else {
      // Demo mode - use defaults
      setLastModel('Gemini')
      setLastInferenceLatency(250)
    }
  }, [mode])

  // Check Solana/ElevenLabs status (simplified - in real app would check actual services)
  useEffect(() => {
    // In demo mode, these are mocked
    if (mode === 'demo') {
      setSolanaStatus('mocked')
      setElevenLabsStatus('mocked')
    } else {
      // In live mode, we'd check actual service status
      // For now, assume they're mocked unless we have evidence otherwise
      setSolanaStatus('mocked')
      setElevenLabsStatus('mocked')
    }
  }, [mode])

  const getStatusIcon = (status: boolean | null) => {
    if (status === null) return <AlertCircle className="w-4 h-4 text-muted-foreground" />
    return status ? (
      <CheckCircle2 className="w-4 h-4 text-success" />
    ) : (
      <XCircle className="w-4 h-4 text-destructive" />
    )
  }

  const getStatusBadge = (status: boolean | null, label: string) => {
    if (status === null) {
      return <Badge variant="secondary">Unknown</Badge>
    }
    return status ? (
      <Badge variant="default" className="bg-success text-success-foreground">{label}</Badge>
    ) : (
      <Badge variant="destructive">{label}</Badge>
    )
  }

  const getServiceBadge = (status: 'mocked' | 'real' | 'unknown') => {
    switch (status) {
      case 'real':
        return <Badge variant="default" className="bg-success text-success-foreground">Real</Badge>
      case 'mocked':
        return <Badge variant="secondary">Mocked</Badge>
      default:
        return <Badge variant="outline">Unknown</Badge>
    }
  }

  return (
    <>
      {/* Toggle Button - Fixed bottom right */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          "fixed bottom-4 right-4 lg:bottom-6 lg:right-6 z-50 flex items-center gap-2 px-3 py-2 sm:px-4 sm:py-2.5",
          "bg-panel border border-border rounded-lg shadow-lg",
          "hover:bg-muted transition-all duration-200",
          "focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
          isOpen && "bg-accent text-accent-foreground"
        )}
        aria-label={isOpen ? "Close proof drawer" : "Open proof drawer"}
        aria-expanded={isOpen}
      >
        <Activity className="w-4 h-4" />
        <span className="text-sm font-medium">Proof</span>
        {isOpen ? (
          <ChevronDown className="w-4 h-4" />
        ) : (
          <ChevronUp className="w-4 h-4" />
        )}
      </button>

      {/* Drawer */}
      {isOpen && (
        <div
          className={cn(
            "fixed bottom-24 right-4 lg:right-6 z-40 w-[calc(100vw-2rem)] sm:w-96 max-w-sm",
            "bg-panel border border-border rounded-lg shadow-xl",
            "animate-in fade-in duration-200",
            "max-h-[calc(100vh-8rem)] overflow-y-auto"
          )}
          role="region"
          aria-label="System proof drawer"
        >
          <Card className="border-0 shadow-none">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-base flex items-center gap-2">
                  <Zap className="w-4 h-4" />
                  System Proof
                </CardTitle>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setIsOpen(false)}
                  className="h-6 w-6 p-0"
                  aria-label="Close drawer"
                >
                  <ChevronDown className="w-4 h-4" />
                </Button>
              </div>
              <CardDescription className="text-xs">
                Real-time system status for judges
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4 pt-0">
              {/* API Status */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Server className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">API Status</span>
                  </div>
                  {getStatusBadge(apiLatency !== null, apiLatency !== null ? 'Online' : 'Offline')}
                </div>
                {apiLatency !== null && (
                  <div className="pl-6 text-xs text-muted-foreground">
                    Latency: <span className="font-mono font-semibold text-foreground">{apiLatency}ms</span>
                  </div>
                )}
              </div>

              {/* WebSocket Status */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">WebSocket</span>
                  </div>
                  {getStatusBadge(isConnected && !maxAttemptsReached, isConnected && !maxAttemptsReached ? 'Connected' : 'Disconnected')}
                </div>
                <div className="pl-6 space-y-1 text-xs text-muted-foreground">
                  <div>Mode: <span className="font-mono text-foreground">{wsMode || 'unknown'}</span></div>
                  {reconnectAttempts > 0 && (
                    <div>Reconnect attempts: <span className="font-mono text-foreground">{reconnectAttempts}/5</span></div>
                  )}
                  {maxAttemptsReached && (
                    <div className="text-destructive">Max attempts reached</div>
                  )}
                </div>
              </div>

              {/* Mode */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Zap className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">Mode</span>
                  </div>
                  <Badge variant={mode === 'live' ? 'default' : 'secondary'}>
                    {mode === 'live' ? 'Live' : 'Demo'}
                  </Badge>
                </div>
              </div>

              {/* AI Model Info */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Brain className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">Last AI Model</span>
                  </div>
                  {lastModel ? (
                    <Badge variant="outline" className="font-mono text-xs">
                      {lastModel}
                    </Badge>
                  ) : (
                    <Badge variant="secondary">Unknown</Badge>
                  )}
                </div>
                {lastInferenceLatency !== null && (
                  <div className="pl-6 space-y-1 text-xs text-muted-foreground">
                    <div className="flex items-center gap-2">
                      <Clock className="w-3 h-3" />
                      <span>
                        Inference: <span className="font-mono font-semibold text-foreground">{lastInferenceLatency}ms</span>
                      </span>
                    </div>
                    <div className="text-xs">
                      {lastInferenceLatency < 500 ? '⚡ Fast' : lastInferenceLatency < 2000 ? '✓ Good' : '⚠ Slow'}
                    </div>
                  </div>
                )}
              </div>

              {/* Solana Status */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Server className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">Solana</span>
                  </div>
                  {getServiceBadge(solanaStatus)}
                </div>
              </div>

              {/* ElevenLabs Status */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Server className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">ElevenLabs</span>
                  </div>
                  {getServiceBadge(elevenLabsStatus)}
                </div>
              </div>

              {/* Footer */}
              <div className="pt-3 border-t border-border">
                <p className="text-xs text-muted-foreground text-center">
                  Last updated: {new Date().toLocaleTimeString()}
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </>
  )
}

