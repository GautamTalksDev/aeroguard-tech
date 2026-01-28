import React, { useEffect, useState } from 'react'
import { Activity, Wifi, WifiOff, AlertCircle } from 'lucide-react'

// Define the response type
interface HealthResponse {
    status: string
    api: string
    mongodb_mode: string
    services: {
        gemini: { status: string; available: boolean }
        mongodb: { status: string; available: boolean }
        solana: { status: string; available: boolean }
    }
}

export function StatusPill() {
    const [status, setStatus] = useState<'healthy' | 'degraded' | 'offline' | 'checking'>('checking')
    const [details, setDetails] = useState<HealthResponse | null>(null)

    const checkStatus = async () => {
        try {
            const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
            const isDev = import.meta.env.DEV
            const baseUrl = isDev ? `${protocol}//localhost:8000` : window.location.origin

            const response = await fetch(`${baseUrl}/api/v1/health`, {
                signal: AbortSignal.timeout(3000)
            })

            if (response.ok) {
                const data = await response.json()
                setDetails(data)

                // Determine overall status
                if (data.status === 'healthy') {
                    setStatus('healthy')
                } else {
                    setStatus('degraded')
                }
            } else {
                setStatus('offline')
            }
        } catch (e) {
            setStatus('offline')
        }
    }

    useEffect(() => {
        checkStatus()
        const interval = setInterval(checkStatus, 30000) // Check every 30s
        return () => clearInterval(interval)
    }, [])

    if (status === 'checking') {
        return (
            <div className="flex items-center space-x-2 px-3 py-1 rounded-full bg-slate-800 border border-slate-700">
                <Activity className="w-3 h-3 text-slate-400 animate-pulse" />
                <span className="text-xs text-slate-400 font-medium">Checking...</span>
            </div>
        )
    }

    if (status === 'offline') {
        return (
            <div className="flex items-center space-x-2 px-3 py-1 rounded-full bg-red-900/30 border border-red-800">
                <WifiOff className="w-3 h-3 text-red-500" />
                <span className="text-xs text-red-400 font-medium">System Offline</span>
            </div>
        )
    }

    const isMock = details?.mongodb_mode === 'mock'

    return (
        <div className={`flex items-center space-x-2 px-3 py-1 rounded-full border ${status === 'healthy'
                ? isMock ? 'bg-amber-900/30 border-amber-800' : 'bg-emerald-900/30 border-emerald-800'
                : 'bg-yellow-900/30 border-yellow-800'
            }`}>
            <div className="flex items-center space-x-1.5">
                <div className={`w-2 h-2 rounded-full ${status === 'healthy'
                        ? isMock ? 'bg-amber-500' : 'bg-emerald-500'
                        : 'bg-yellow-500'
                    } animate-pulse`} />
                <span className={`text-xs font-medium ${status === 'healthy'
                        ? isMock ? 'text-amber-400' : 'text-emerald-400'
                        : 'text-yellow-400'
                    }`}>
                    {status === 'healthy' ? (isMock ? 'DEMO MODE' : 'OPERATIONAL') : 'DEGRADED'}
                </span>
            </div>
        </div>
    )
}
