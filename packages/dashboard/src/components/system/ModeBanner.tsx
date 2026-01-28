import React, { useState, useEffect } from 'react'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { AlertCircle, CheckCircle2, XCircle } from 'lucide-react'
import axios from 'axios'

export default function ModeBanner() {
    const [systemStatus, setSystemStatus] = useState<any>(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const checkStatus = async () => {
            try {
                const response = await axios.get('/ready')
                setSystemStatus(response.data)
            } catch (error) {
                console.error('Failed to check system status', error)
                setSystemStatus({ status: 'not_ready', error: 'Failed to connect to API' })
            } finally {
                setLoading(false)
            }
        }

        checkStatus()
        // Check every 30 seconds
        const interval = setInterval(checkStatus, 30000)
        return () => clearInterval(interval)
    }, [])

    if (loading) return null

    const isReady = systemStatus?.status === 'ready'
    const systemInfo = systemStatus?.system_status || {}

    // Determine mode based on backend status
    const isRealtime = isReady &&
        systemInfo.mongo_connected &&
        systemInfo.llm_provider_reachable

    // Check for any unhealthy dependencies
    const unhealthyDeps = []
    if (!systemInfo.mongo_connected) unhealthyDeps.push('MongoDB')
    if (!systemInfo.llm_provider_reachable) unhealthyDeps.push('LLM')
    if (!systemInfo.elevenlabs_reachable) unhealthyDeps.push('ElevenLabs')
    if (!systemInfo.solana_rpc_reachable) unhealthyDeps.push('Solana')

    // Don't show banner if everything is healthy and in real-time mode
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
                    <div className="flex items-center gap-1">
                        {systemInfo.mongo_connected ? (
                            <CheckCircle2 className="w-4 h-4 text-success" />
                        ) : (
                            <XCircle className="w-4 h-4 text-destructive" />
                        )}
                        <span className="text-xs">DB</span>
                    </div>
                    <div className="flex items-center gap-1">
                        {systemInfo.llm_provider_reachable ? (
                            <CheckCircle2 className="w-4 h-4 text-success" />
                        ) : (
                            <XCircle className="w-4 h-4 text-destructive" />
                        )}
                        <span className="text-xs">LLM</span>
                    </div>
                    <div className="flex items-center gap-1">
                        {systemInfo.websocket_active_connections !== undefined ? (
                            <CheckCircle2 className="w-4 h-4 text-success" />
                        ) : (
                            <XCircle className="w-4 h-4 text-destructive" />
                        )}
                        <span className="text-xs">WS</span>
                    </div>
                </div>
            </div>
        </Alert>
    )
}
