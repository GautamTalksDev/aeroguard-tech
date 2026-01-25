import React, { useState, useEffect } from 'react'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from '@/components/ui/sheet'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { CheckCircle2, XCircle, RefreshCw, Database, Brain, Mic, Coins, Wifi, AlertCircle } from 'lucide-react'
import axios from 'axios'
import { toast } from 'sonner'

interface ProofDrawerProps {
    open: boolean
    onOpenChange: (open: boolean) => void
}

export default function ProofDrawer({ open, onOpenChange }: ProofDrawerProps) {
    const [proofData, setProofData] = useState<any>(null)
    const [loading, setLoading] = useState(false)

    const fetchProofData = async () => {
        setLoading(true)
        try {
            const response = await axios.get('/api/v1/debug/proof')
            setProofData(response.data)
        } catch (error) {
            console.error('Failed to fetch proof data', error)
            toast.error('Failed to load proof data')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        if (open) {
            fetchProofData()
        }
    }, [open])

    const getServiceIcon = (service: string) => {
        const icons: Record<string, any> = {
            gemini: Brain,
            openrouter: Brain,
            elevenlabs: Mic,
            solana: Coins,
            mongodb: Database,
            websocket: Wifi
        }
        return icons[service] || AlertCircle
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
                                    {Object.entries(proofData.services || {}).map(([key, service]: [string, any]) => {
                                        const Icon = getServiceIcon(key)
                                        return (
                                            <div key={key} className="flex items-center justify-between p-3 rounded-lg border border-border">
                                                <div className="flex items-center gap-3">
                                                    <Icon className="w-5 h-5 text-primary" />
                                                    <div>
                                                        <div className="font-medium capitalize">{service.provider || key}</div>
                                                        <div className="text-xs text-muted-foreground">
                                                            {service.model && `Model: ${service.model}`}
                                                            {service.voice_id && `Voice: ${service.voice_id}`}
                                                            {service.network && `Network: ${service.network}`}
                                                            {service.database && `DB: ${service.database}`}
                                                            {service.active_connections !== undefined && `Connections: ${service.active_connections}`}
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
                            <Card>
                                <CardHeader>
                                    <CardTitle className="text-lg">Recent Provider Calls</CardTitle>
                                </CardHeader>
                                <CardContent>
                                    <ScrollArea className="h-[300px]">
                                        <div className="space-y-3">
                                            {proofData.recent_audits?.length > 0 ? (
                                                proofData.recent_audits.map((audit: any, idx: number) => (
                                                    <div key={idx} className="p-3 rounded-lg border border-border bg-muted/30">
                                                        <div className="flex items-start justify-between mb-2">
                                                            <div>
                                                                <div className="font-medium text-sm">{audit.action}</div>
                                                                <div className="text-xs text-muted-foreground">
                                                                    {new Date(audit.timestamp).toLocaleString()}
                                                                </div>
                                                            </div>
                                                            <Badge variant="outline" className="text-xs">
                                                                {audit.actor}
                                                            </Badge>
                                                        </div>

                                                        {audit.provider_details && Object.keys(audit.provider_details).length > 0 && (
                                                            <div className="mt-2 space-y-2">
                                                                {audit.provider_details.llm && (
                                                                    <div className="text-xs bg-background p-2 rounded">
                                                                        <span className="font-semibold">LLM:</span> {audit.provider_details.llm.models?.join(', ')}
                                                                        {audit.provider_details.llm.latency_ms && ` | ${audit.provider_details.llm.latency_ms}ms`}
                                                                        {audit.provider_details.llm.confidence && ` | ${(audit.provider_details.llm.confidence * 100).toFixed(1)}% confidence`}
                                                                    </div>
                                                                )}
                                                                {audit.provider_details.elevenlabs && (
                                                                    <div className="text-xs bg-background p-2 rounded">
                                                                        <span className="font-semibold">ElevenLabs:</span> {audit.provider_details.elevenlabs.request_id}
                                                                        {audit.provider_details.elevenlabs.latency_ms && ` | ${audit.provider_details.elevenlabs.latency_ms}ms`}
                                                                        {audit.provider_details.elevenlabs.status && ` | ${audit.provider_details.elevenlabs.status}`}
                                                                    </div>
                                                                )}
                                                                {audit.provider_details.solana && (
                                                                    <div className="text-xs bg-background p-2 rounded font-mono">
                                                                        <span className="font-semibold">Solana:</span> {audit.provider_details.solana.tx_signature}
                                                                        {audit.provider_details.solana.status && ` | ${audit.provider_details.solana.status}`}
                                                                    </div>
                                                                )}
                                                            </div>
                                                        )}
                                                    </div>
                                                ))
                                            ) : (
                                                <div className="text-sm text-muted-foreground italic text-center py-4">
                                                    No recent provider calls
                                                </div>
                                            )}
                                        </div>
                                    </ScrollArea>
                                </CardContent>
                            </Card>

                            {/* Vector Search Proof */}
                            {proofData.vector_search_proof?.length > 0 && (
                                <Card>
                                    <CardHeader>
                                        <CardTitle className="text-lg">Vector Search Evidence</CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        <div className="space-y-2">
                                            {proofData.vector_search_proof.map((proof: any, idx: number) => (
                                                <div key={idx} className="flex items-center justify-between p-2 rounded bg-muted/30 text-sm">
                                                    <div className="font-mono text-xs">{proof.incident_id}</div>
                                                    <div className="flex items-center gap-2">
                                                        <Badge variant="outline" className="text-xs">
                                                            {proof.embedding_dimension}D embedding
                                                        </Badge>
                                                        <CheckCircle2 className="w-4 h-4 text-success" />
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    </CardContent>
                                </Card>
                            )}

                            {/* Proof Metadata */}
                            <Card>
                                <CardHeader>
                                    <CardTitle className="text-lg">Proof Summary</CardTitle>
                                </CardHeader>
                                <CardContent>
                                    <div className="grid grid-cols-3 gap-4 text-center">
                                        <div>
                                            <div className="text-2xl font-bold text-primary">
                                                {proofData.proof_metadata?.audit_log_count || 0}
                                            </div>
                                            <div className="text-xs text-muted-foreground">Audit Logs</div>
                                        </div>
                                        <div>
                                            <div className="text-2xl font-bold text-primary">
                                                {proofData.proof_metadata?.metrics_count || 0}
                                            </div>
                                            <div className="text-xs text-muted-foreground">Metrics</div>
                                        </div>
                                        <div>
                                            <div className="text-2xl font-bold text-primary">
                                                {proofData.proof_metadata?.vector_embeddings_count || 0}
                                            </div>
                                            <div className="text-xs text-muted-foreground">Vector Embeddings</div>
                                        </div>
                                    </div>
                                    <div className="mt-4 text-xs text-muted-foreground text-center">
                                        Last updated: {new Date(proofData.timestamp).toLocaleString()}
                                    </div>
                                </CardContent>
                            </Card>
                        </>
                    ) : (
                        <div className="text-center py-8 text-muted-foreground">No proof data available</div>
                    )}
                </div>
            </SheetContent>
        </Sheet>
    )
}
