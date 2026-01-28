import React, { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Plus, Sparkles, Trash2, UploadCloud } from 'lucide-react'
import { cn } from '@/lib/utils'

interface IngestPanelProps {
    signals: any[]
    onAddSignal: (signal: any) => void
    onRemoveSignal: (index: number) => void
    onClear: () => void
}

export default function IngestPanel({ signals, onAddSignal, onRemoveSignal, onClear }: IngestPanelProps) {
    const [rawInput, setRawInput] = useState('')
    const [jsonError, setJsonError] = useState<string | null>(null)

    const handleAddRaw = () => {
        try {
            const parsed = JSON.parse(rawInput)
            // If array, add all
            if (Array.isArray(parsed)) {
                parsed.forEach(s => onAddSignal(s))
            } else {
                onAddSignal(parsed)
            }
            setRawInput('')
            setJsonError(null)
        } catch (e) {
            setJsonError('Invalid JSON format')
        }
    }

    const handleSimulate = () => {
        const types = ['log_anomaly', 'auth_failure', 'dark_web_match', 'transaction_spike']
        const sources = ['firewall', 'idp', 'threat_intel', 'payment_gateway']

        const newSignal = {
            signal_id: `sig_${Math.random().toString(36).substr(2, 9)}`,
            type: types[Math.floor(Math.random() * types.length)],
            source: sources[Math.floor(Math.random() * sources.length)],
            timestamp: new Date().toISOString(),
            value: Math.random(),
            metadata: {
                raw_event: `Simulated event detected at ${new Date().toLocaleTimeString()}`,
                severity: Math.random() > 0.7 ? 'critical' : 'medium'
            }
        }
        onAddSignal(newSignal)
    }

    return (
        <Card className="h-full flex flex-col p-4">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold flex items-center gap-2">
                    <UploadCloud className="w-5 h-5" />
                    Signal Ingest
                </h2>
                <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={handleSimulate}>
                        <Sparkles className="w-4 h-4 mr-2" />
                        Simulate
                    </Button>
                    <Button variant="ghost" size="sm" onClick={onClear} disabled={signals.length === 0}>
                        <Trash2 className="w-4 h-4" />
                    </Button>
                </div>
            </div>

            <div className="space-y-4 flex-1 flex flex-col min-h-0">
                <div className="space-y-2">
                    <Textarea
                        placeholder="Paste raw JSON signal(s) here..."
                        className={cn("font-mono text-xs min-h-[100px]", jsonError && "border-destructive focus-visible:ring-destructive")}
                        value={rawInput}
                        onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setRawInput(e.target.value)}
                    />
                    {jsonError && <p className="text-xs text-destructive">{jsonError}</p>}
                    <Button size="sm" className="w-full" onClick={handleAddRaw} disabled={!rawInput.trim()}>
                        <Plus className="w-4 h-4 mr-2" />
                        Add Manual Signal
                    </Button>
                </div>

                <div className="border-t border-border pt-4 flex-1 flex flex-col min-h-0">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-muted-foreground">Staged Signals</span>
                        <Badge variant="secondary">{signals.length}</Badge>
                    </div>
                    <ScrollArea className="flex-1 rounded-md border border-border bg-muted/20 p-2">
                        {signals.length === 0 ? (
                            <div className="h-full flex items-center justify-center text-muted-foreground text-xs italic">
                                No signals staged
                            </div>
                        ) : (
                            <div className="space-y-2">
                                {signals.map((signal, idx) => (
                                    <div key={idx} className="bg-background p-2 rounded border border-border text-xs relative group">
                                        <button
                                            onClick={() => onRemoveSignal(idx)}
                                            className="absolute top-1 right-1 opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-destructive/10 rounded text-destructive"
                                        >
                                            <Trash2 className="w-3 h-3" />
                                        </button>
                                        <div className="font-semibold text-primary truncate pr-4">{signal.type || 'Unknown Type'}</div>
                                        <div className="text-muted-foreground truncate">{signal.source}</div>
                                        <div className="font-mono text-[10px] text-muted-foreground mt-1 truncate">
                                            {JSON.stringify(signal.metadata || {})}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </ScrollArea>
                </div>
            </div>
        </Card>
    )
}
