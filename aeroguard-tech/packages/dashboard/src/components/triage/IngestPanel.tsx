import React, { useState, useCallback } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Plus, Sparkles, Trash2, UploadCloud } from 'lucide-react'
import { cn } from '@/lib/utils'

interface SignalMetadata {
    raw_event: string
    severity: 'critical' | 'medium' | 'low'
    [key: string]: unknown
}

interface Signal {
    signal_id: string
    type: string
    source: string
    timestamp: string
    value: number
    metadata?: SignalMetadata
}

interface IngestPanelProps {
    signals: Signal[]
    onAddSignal: (signal: Signal) => void
    onRemoveSignal: (index: number) => void
    onClear: () => void
}

const SIGNAL_TYPES = ['log_anomaly', 'auth_failure', 'dark_web_match', 'transaction_spike'] as const
const SIGNAL_SOURCES = ['firewall', 'idp', 'threat_intel', 'payment_gateway'] as const

function generateSignalId(): string {
    return `sig_${Math.random().toString(36).substring(2, 11)}`
}

function parseJsonInput(input: string): Signal | Signal[] | null {
    try {
        return JSON.parse(input)
    } catch {
        return null
    }
}

function isValidSignal(obj: unknown): obj is Signal {
    if (typeof obj !== 'object' || obj === null) {
        return false
    }
    const signal = obj as Record<string, unknown>
    return (
        typeof signal.signal_id === 'string' &&
        typeof signal.type === 'string' &&
        typeof signal.source === 'string' &&
        typeof signal.timestamp === 'string' &&
        typeof signal.value === 'number'
    )
}

export default function IngestPanel({
    signals,
    onAddSignal,
    onRemoveSignal,
    onClear,
}: IngestPanelProps) {
    const [rawInput, setRawInput] = useState('')
    const [jsonError, setJsonError] = useState<string | null>(null)

    const handleAddRaw = useCallback(() => {
        const parsed = parseJsonInput(rawInput)

        if (parsed === null) {
            setJsonError('Invalid JSON format')
            return
        }

        setJsonError(null)

        if (Array.isArray(parsed)) {
            const validSignals = parsed.filter(isValidSignal)
            if (validSignals.length === 0) {
                setJsonError('No valid signals found in array')
                return
            }
            validSignals.forEach(onAddSignal)
        } else if (isValidSignal(parsed)) {
            onAddSignal(parsed)
        } else {
            setJsonError('Signal does not match expected schema')
            return
        }

        setRawInput('')
    }, [rawInput, onAddSignal])

    const handleSimulate = useCallback(() => {
        const randomType = SIGNAL_TYPES[Math.floor(Math.random() * SIGNAL_TYPES.length)]
        const randomSource = SIGNAL_SOURCES[Math.floor(Math.random() * SIGNAL_SOURCES.length)]
        const isCritical = Math.random() > 0.7

        const newSignal: Signal = {
            signal_id: generateSignalId(),
            type: randomType,
            source: randomSource,
            timestamp: new Date().toISOString(),
            value: Math.random(),
            metadata: {
                raw_event: `Simulated event detected at ${new Date().toLocaleTimeString()}`,
                severity: isCritical ? 'critical' : 'medium',
            },
        }
        onAddSignal(newSignal)
    }, [onAddSignal])

    const handleRemoveSignal = useCallback(
        (index: number) => {
            onRemoveSignal(index)
        },
        [onRemoveSignal]
    )

    const handleClear = useCallback(() => {
        onClear()
    }, [onClear])

    const handleTextareaChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
        setRawInput(e.target.value)
    }, [])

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
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={handleClear}
                        disabled={signals.length === 0}
                        aria-label="Clear all signals"
                    >
                        <Trash2 className="w-4 h-4" />
                    </Button>
                </div>
            </div>

            <div className="space-y-4 flex-1 flex flex-col min-h-0">
                <div className="space-y-2">
                    <Textarea
                        placeholder="Paste raw JSON signal(s) here..."
                        className={cn(
                            'font-mono text-xs min-h-[100px]',
                            jsonError && 'border-destructive focus-visible:ring-destructive'
                        )}
                        value={rawInput}
                        onChange={handleTextareaChange}
                        aria-invalid={jsonError !== null}
                        aria-describedby={jsonError ? 'json-error' : undefined}
                    />
                    {jsonError && (
                        <p className="text-xs text-destructive" id="json-error">
                            {jsonError}
                        </p>
                    )}
                    <Button
                        size="sm"
                        className="w-full"
                        onClick={handleAddRaw}
                        disabled={!rawInput.trim()}
                    >
                        <Plus className="w-4 h-4 mr-2" />
                        Add Manual Signal
                    </Button>
                </div>

                <div className="border-t border-border pt-4 flex-1 flex flex-col min-h-0">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-muted-foreground">
                            Staged Signals
                        </span>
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
                                    <div
                                        key={`${signal.signal_id}-${idx}`}
                                        className="bg-background p-2 rounded border border-border text-xs relative group"
                                    >
                                        <button
                                            onClick={() => handleRemoveSignal(idx)}
                                            className="absolute top-1 right-1 opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-destructive/10 rounded text-destructive"
                                            aria-label={`Remove signal ${signal.signal_id}`}
