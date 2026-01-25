import React, { useState, useEffect } from 'react'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { useWebSocket } from '@/hooks/useWebSocket'
import { Activity, RefreshCw, CheckCircle2, XCircle, AlertCircle, Clock } from 'lucide-react'
import { cn } from '@/lib/utils'
import axios from 'axios'

interface DiagnosticsDrawerProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

interface HealthStatus {
  api: 'checking' | 'online' | 'offline'
  websocket: 'checking' | 'connected' | 'disconnected' | 'max_attempts'
  lastCheck: Date | null
}

export default function DiagnosticsDrawer({ open, onOpenChange }: DiagnosticsDrawerProps) {
  const { isConnected, reconnectAttempts, maxAttemptsReached, mode: wsMode } = useWebSocket()
  const [healthStatus, setHealthStatus] = useState<HealthStatus>({
    api: 'checking',
    websocket: 'checking',
    lastCheck: null
  })
  const [isRefreshing, setIsRefreshing] = useState(false)

  const checkHealth = async () => {
    setIsRefreshing(true)
    setHealthStatus(prev => ({ ...prev, api: 'checking', websocket: 'checking' }))

    try {
      const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
      const isDev = import.meta.env.DEV
      const baseUrl = isDev ? `${protocol}//localhost:8000` : window.location.origin
      
      const response = await fetch(`${baseUrl}/api/v1/health`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000),
      })

      setHealthStatus({
        api: response.ok ? 'online' : 'offline',
        websocket: maxAttemptsReached ? 'max_attempts' : isConnected ? 'connected' : 'disconnected',
        lastCheck: new Date()
      })
    } catch (error) {
      setHealthStatus({
        api: 'offline',
        websocket: maxAttemptsReached ? 'max_attempts' : isConnected ? 'connected' : 'disconnected',
        lastCheck: new Date()
      })
    } finally {
      setIsRefreshing(false)
    }
  }

  useEffect(() => {
    if (open) {
      checkHealth()
    }
  }, [open])

  useEffect(() => {
    setHealthStatus(prev => ({
      ...prev,
      websocket: maxAttemptsReached ? 'max_attempts' : isConnected ? 'connected' : 'disconnected'
    }))
  }, [isConnected, maxAttemptsReached])

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'online':
      case 'connected':
        return <CheckCircle2 className="w-4 h-4 text-success" />
      case 'offline':
      case 'disconnected':
      case 'max_attempts':
        return <XCircle className="w-4 h-4 text-destructive" />
      default:
        return <Activity className="w-4 h-4 text-muted-foreground animate-pulse" />
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'online':
      case 'connected':
        return <Badge variant="default" className="bg-success text-success-foreground">Online</Badge>
      case 'offline':
      case 'disconnected':
        return <Badge variant="destructive">Offline</Badge>
      case 'max_attempts':
        return <Badge variant="destructive">Max Attempts Reached</Badge>
      default:
        return <Badge variant="secondary">Checking...</Badge>
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Activity className="w-5 h-5" />
            System Diagnostics
          </DialogTitle>
          <DialogDescription>
            Real-time status of API and WebSocket connections
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* API Status */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {getStatusIcon(healthStatus.api)}
                <span className="font-medium">API Server</span>
              </div>
              {getStatusBadge(healthStatus.api)}
            </div>
            <div className="pl-6 space-y-1 text-sm text-muted-foreground">
              <p>Endpoint: {import.meta.env.DEV ? 'http://localhost:8000' : window.location.origin}</p>
              {healthStatus.lastCheck && (
                <p className="flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  Last checked: {healthStatus.lastCheck.toLocaleTimeString()}
                </p>
              )}
            </div>
          </div>

          {/* WebSocket Status */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {getStatusIcon(healthStatus.websocket)}
                <span className="font-medium">WebSocket</span>
              </div>
              {getStatusBadge(healthStatus.websocket)}
            </div>
            <div className="pl-6 space-y-1 text-sm text-muted-foreground">
              <p>Mode: {wsMode || 'unknown'}</p>
              <p>Reconnect attempts: {reconnectAttempts} / 5</p>
              {maxAttemptsReached && (
                <div className="flex items-center gap-2 mt-2 p-2 bg-destructive/10 border border-destructive/20 rounded-md">
                  <AlertCircle className="w-4 h-4 text-destructive" />
                  <p className="text-destructive text-xs">
                    Maximum reconnection attempts reached. WebSocket will not retry automatically.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end gap-2 pt-4 border-t border-border">
            <Button
              variant="outline"
              onClick={checkHealth}
              disabled={isRefreshing}
            >
              {isRefreshing ? (
                <>
                  <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                  Checking...
                </>
              ) : (
                <>
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Refresh Status
                </>
              )}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}

