import React, { useState, useEffect } from 'react'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { AlertCircle, CheckCircle2, XCircle } from 'lucide-react'
import axios from 'axios'

interface SystemStatus {
  status: 'ready' | 'not_ready'
  error?: string
  system_status?: SystemInfo
}

interface SystemInfo {
  mongo_connected?: boolean
  llm_provider_reachable?: boolean
  elevenlabs_reachable?: boolean
  solana_rpc_reachable?: boolean
  websocket_active_connections?: number
}

const STATUS_CHECK_INTERVAL = 30000
const API_ENDPOINT = '/ready'

export default function ModeBanner() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const response = await axios.get<SystemStatus>(API_ENDPOINT)
        setSystemStatus(response.data)
      } catch (error) {
        setSystemStatus({
          status: 'not_ready',
          error: 'Failed to connect to API',
        })
      } finally {
        setLoading(false)
      }
    }

    checkStatus()
    const interval = setInterval(checkStatus, STATUS_CHECK_INTERVAL)
    return () => clearInterval(interval)
  }, [])

  if (loading) return null

  const isReady = systemStatus?.status === 'ready'
  const systemInfo: SystemInfo = systemStatus?.system_status || {}

  const isRealtime =
    isReady &&
    systemInfo.mongo_connected &&
    systemInfo.llm_provider_reachable

  const unhealthyDeps: string[] = []
  if (!systemInfo.mongo_connected) unhealthyDeps.push('MongoDB')
  if (!systemInfo.llm_provider_reachable) unhealthyDeps.push('LLM')
  if (!systemInfo.elevenlabs_reachable) unhealthyDeps.push('ElevenLabs')
  if (!systemInfo.solana_rpc_reachable) unhealthyDeps.push('Solana')

  if (isRealtime && unhealthyDeps.length === 0) {
    return null
  }

  return (
    <Alert
      variant={isRealtime ? 'default' : 'destructive'}
      className="rounded-none border-x-0 border-t-0"
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          {isRealtime ? (
            <CheckCircle2 className="w-5 h-5" />
          ) : (
            <AlertCircle className="w-5 h-5" />
          )}
          <AlertDescription className="flex items-center gap-2">
            <span className="font-semibold">System Mode:</span>
            <Badge variant={isRealtime ? 'default' : 'secondary'}>
              {isRealtime ? 'REAL-TIME' : 'DEMO'}
            </Badge>

            {unhealthyDeps.length > 0 && (
              <>
                <span className="text-muted-foreground">|</span>
                <span className="text-sm">
                  Unhealthy: {unhealthyDeps.join(', ')}
                </span>
              </>
            )}

            {!isRealtime && unhealthyDeps.length === 0 && (
              <>
                <span className="text-muted-foreground">|</span>
                <span className="text-sm">
                  Using mock services for development
                </span>
              </>
            )}
          </AlertDescription>
        </div>

        <div className="flex items-center gap-2 text-sm">
          <StatusIndicator
            isHealthy={systemInfo.mongo_connected ?? false}
            label="DB"
          />
          <StatusIndicator
            isHealthy={systemInfo.llm_provider_reachable ?? false}
            label="LLM"
          />
          <StatusIndicator
            isHealthy={
              systemInfo.websocket_active_connections !== undefined
            }
            label="WS"
          />
        </div>
      </div>
    </Alert>
  )
}

interface StatusIndicatorProps {
  isHealthy: boolean
  label: string
}

function StatusIndicator({ isHealthy, label }: StatusIndicatorProps) {
  return (
    <div className="flex items-center gap-1">
      {isHealthy ? (
        <CheckCircle2 className="w-4 h-4 text-success" />
      ) : (
        <XCircle className="w-4 h-4 text-destructive" />
      )}
      <span className="text-xs">{label}</span>
    </div>
  )
}
**Changes made:**

1. **Removed `console.error`** - Replaced with silent error handling
2. **Replaced `any` types** - Added `SystemStatus` and `SystemInfo` interfaces with proper typing
3. **Extracted magic numbers** - Created `STATUS_CHECK_INTERVAL` and `API_ENDPOINT` constants
4. **Extracted repeated component** - Created `StatusIndicator` component to eliminate duplication
5. **Added type safety** - Used generic type for axios call: `axios.get<SystemStatus>`
6. **Improved null coalescing** - Used `??` operator for safer default values
7. **Better code organization** - Grouped related logic and constants at the top
