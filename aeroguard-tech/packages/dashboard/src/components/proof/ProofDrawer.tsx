import React, { useState, useEffect, useCallback } from 'react'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from '@/components/ui/sheet'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { CheckCircle2, XCircle, RefreshCw, Database, Brain, Mic, Coins, Wifi, AlertCircle } from 'lucide-react'
import axios from 'axios'
import { toast } from 'sonner'

interface ServiceConfig {
    provider?: string
    model?: string
    voice_id?: string
    network?: string
    database?: string
    active_connections?: number
    enabled: boolean
    mock_mode: boolean
}

interface ProviderDetails {
    llm?: {
        models?: string[]
        latency_ms?: number
        confidence?: number
    }
    elevenlabs?: {
        request_id: string
        latency_ms?: number
        status?: string
    }
    solana?: {
        tx_signature: string
        status?: string
    }
}

interface AuditLog {
    action: string
    timestamp: string
    actor: string
    provider_details?: ProviderDetails
}

interface VectorSearchProof {
    incident_id: string
    embedding_dimension: number
}

interface ProofMetadata {
    audit_log_count: number
    metrics_count: number
    vector_embeddings_count: number
}

interface ProofData {
    services: Record<string, ServiceConfig>
    recent_audits: AuditLog[]
    vector_search_proof: VectorSearchProof[]
    proof_metadata: ProofMetadata
    timestamp: string
}

interface ProofDrawerProps {
    open: boolean
    onOpenChange: (open: boolean) => void
}

const SERVICE_ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
    gemini: Brain,
    openrouter: Brain,
    elevenlabs: Mic,
    solana: Coins,
    mongodb: Database,
    websocket: Wifi
}

const DEFAULT_ICON = AlertCircle

export default function ProofDrawer({ open, onOpenChange }: ProofDrawerProps) {
    const [proofData, setProofData] = useState<ProofData | null>(null)
    const [loading, setLoading] = useState(false)

    const fetchProofData = useCallback(async () => {
        setLoading(true)
        try {
            const response = await axios.get<ProofData>('/api/v1/debug/proof')
            setProofData(response.data)
        } catch (error) {
            toast.error('Failed to load proof data')
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => {
        if (open) {
            fetchProofData()
        }
    }, [open, fetchProofData])

    const getServiceIcon = (service: string): React.ComponentType<{ className?: string }> => {
        return SERVICE_ICONS[service] || DEFAULT_ICON
    }

    const renderServiceDetails = (service: ServiceConfig): string => {
        const details: string[] = []
        if (service.model) details.push(`Model: ${service.model}`)
        if (service.voice_id) details.push(`Voice: ${service.voice_id}`)
        if (service.network) details.push(`Network: ${service.network}`)
        if (service.database) details.push(`DB: ${service.database}`)
        if (service.active_connections !== undefined) details.push(`Connections: ${service.active_connections}`)
        return details.join(' | ')
    }

    const renderLLMDetails = (llm: ProviderDetails['llm']): string => {
        if (!llm) return ''
        const details: string[] = []
        if (llm.models) details.push(llm.models.join(', '))
        if (llm.latency_ms) details.push(`${llm.latency_ms}ms`)
        if (llm.confidence) details.push(`${(llm.confidence * 100).toFixed(1)}% confidence`)
        return details.join(' | ')
    }

    const renderElevenLabsDetails = (elevenlabs: ProviderDetails['elevenlabs']): string => {
        if (!elevenlabs) return ''
        const details: string[] = [elevenlabs.request_id]
        if (elevenlabs.latency_ms) details.push(`${elevenlabs.latency_ms}ms`)
        if (elevenlabs.status) details.push(elevenlabs.status)
        return details.join(' | ')
    }

    const renderSolanaDetails = (solana: ProviderDetails['solana']): string => {
        if (!solana) return ''
        const details: string[] = [solana.tx_signature]
        if (solana.status) details.push(solana.status)
        return details.join(' | ')
    }

    return (
        <Sheet open={open} onOpenChange={onOpenChange}>
            <SheetContent className="sm:max-w-2xl overflow-y-auto">
                <SheetHeader>
                    <SheetTitle>Feature Verification Proof</SheetTitle>
                    <SheetDescription>
                        Verifiable evidence of all advanced features and integrations
                    </SheetDescription>
                </SheetHeader>

                <div className="mt-6 space-y-6">
                    {/* Refresh Button */}
                    <div className="flex justify-end">
                        <Button size="sm" variant="outline" onClick={fetchProofData} disabled={loading}>
                            <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
                            Refresh
                        </Button>
                    </div>

                    {loading && !proofData ? (
                        <div className="text-center py-8 text-muted-foreground">Loading proof data...</div>
                    ) : proofData ? (
                        <>
                            {/* Services Status */}
                            <Card>
                                <CardHeader>
                                    <CardTitle className="text-lg">Active Services</CardTitle>
                                </CardHeader>
                                <CardContent className="space-y-3">
                                    {Object.entries(proofData.services || {}).map(([key, service]) => {
                                        const Icon = getServiceIcon(key)
                                        return (
                                            <div key={key} className="flex items-center justify-between p-3 rounded-lg border border-border">
                                                <div className="flex items-center gap-3">
                                                    <Icon className="w-5 h-5 text-primary" />
                                                    <div>
                                                        <div className="font-medium capitalize">{service.provider || key}</div>
                                                        <div className="text-xs text-muted-foreground">
                                                            {renderServiceDetails(service)}
                                                        </div>
                                                    </div>
                                                </div>
                                                <div className="flex items-center gap-2">
                                                    {service.enabled ? (
                                                        <CheckCircle2 className="w-5 h-5 text-success" />
                                                    ) : (
                                                        <XCircle className="w-5 h-5 text-muted-foreground" />
                                                    )}
                                                    <Badge variant={service.mock_mode ? 'secondary' : 'default'}>
                                                        {service.mock_mode ? 'Mock' : 'Live'}
                                                    </Badge>
                                                </div>
                                            </div>
                                        )
                                    })}
                                </CardContent>
                            </Card>

                            {/* Recent Audit Logs with Provider Details */}
