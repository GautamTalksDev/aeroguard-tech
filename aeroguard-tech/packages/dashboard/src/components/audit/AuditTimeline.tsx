import React, { useState, useCallback } from 'react'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from '@/components/ui/sheet'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Search, Download, Clock, ScanFace, Activity, Code, User } from 'lucide-react'
import { format } from 'date-fns'

interface Actor {
    actor_id: string
    actor_type: string
    role?: string
}

interface Resource {
    resource_id: string
    resource_type: string
}

interface AuditRecord {
    audit_id: string
    timestamp: string
    action_type: string
    actor: Actor
    description: string
    resource?: Resource
    metadata?: Record<string, unknown>
}

interface FilterOptions {
    search?: string
    type?: string
}

interface AuditTimelineProps {
    records: AuditRecord[]
    loading: boolean
    onFilterChange: (filters: FilterOptions) => void
    onExport: () => void
}

const ACTION_TYPE_OPTIONS = [
    { value: 'all', label: 'All Actions' },
    { value: 'signal_ingest', label: 'Ingestion' },
    { value: 'triage_run', label: 'Triage' },
    { value: 'incident_update', label: 'Updates' },
    { value: 'dispatch', label: 'Dispatch' },
] as const

const ACTOR_TYPE_LABELS: Record<string, string> = {
    system: 'AeroGuard System',
    ai: 'AI Agent',
}

export default function AuditTimeline({ records, loading, onFilterChange, onExport }: AuditTimelineProps) {
    const [selectedRecord, setSelectedRecord] = useState<AuditRecord | null>(null)
    const [search, setSearch] = useState('')
    const [typeFilter, setTypeFilter] = useState<string>('all')

    const handleSearch = useCallback(
        (e: React.FormEvent) => {
            e.preventDefault()
            onFilterChange({
                search: search || undefined,
                type: typeFilter === 'all' ? undefined : typeFilter,
            })
        },
        [search, typeFilter, onFilterChange]
    )

    const handleTypeFilterChange = useCallback(
        (value: string) => {
            setTypeFilter(value)
            onFilterChange({
                search: search || undefined,
                type: value === 'all' ? undefined : value,
            })
        },
        [search, onFilterChange]
    )

    const getIconForAction = (action: string): React.ReactNode => {
        if (action.includes('ingest')) return <Activity className="w-4 h-4 text-blue-500" />
        if (action.includes('triage')) return <ScanFace className="w-4 h-4 text-purple-500" />
        if (action.includes('dispatch') || action.includes('freeze')) return <Code className="w-4 h-4 text-orange-500" />
        return <Clock className="w-4 h-4 text-gray-500" />
    }

    const getActorLabel = (actor: Actor): string => {
        return ACTOR_TYPE_LABELS[actor.actor_type] || actor.actor_id
    }

    const formatTimestamp = (timestamp: string): string => {
        try {
            return format(new Date(timestamp), 'MMM dd HH:mm:ss')
        } catch {
            return 'Invalid date'
        }
    }

    const getMetadataKeyCount = (metadata: Record<string, unknown> | undefined): number => {
        return metadata ? Object.keys(metadata).length : 0
    }

    const closeDetailsSheet = () => setSelectedRecord(null)

    return (
        <div className="h-full flex flex-col gap-4">
            {/* Controls */}
            <div className="flex gap-2 items-center bg-card p-2 rounded-lg border border-border">
                <form onSubmit={handleSearch} className="flex-1 flex gap-2">
                    <div className="relative flex-1 max-w-sm">
                        <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                        <Input
                            placeholder="Search audit logs..."
                            className="pl-9 h-9"
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            aria-label="Search audit logs"
                        />
                    </div>
                    <Select value={typeFilter} onValueChange={handleTypeFilterChange}>
                        <SelectTrigger className="w-[150px] h-9" aria-label="Filter by action type">
                            <SelectValue placeholder="Action Type" />
                        </SelectTrigger>
                        <SelectContent>
                            {ACTION_TYPE_OPTIONS.map((option) => (
                                <SelectItem key={option.value} value={option.value}>
                                    {option.label}
                                </SelectItem>
                            ))}
                        </SelectContent>
                    </Select>
                </form>
                <Button variant="outline" size="sm" onClick={onExport} aria-label="Export audit logs as CSV">
                    <Download className="w-4 h-4 mr-2" />
                    Export CSV
                </Button>
            </div>

            {/* Timeline */}
            <div className="flex-1 overflow-hidden border border-border rounded-lg bg-card">
                <ScrollArea className="h-full">
                    <div className="p-0">
                        <table className="w-full text-sm text-left">
                            <thead className="bg-muted/50 text-muted-foreground sticky top-0 z-10">
                                <tr>
                                    <th className="p-3 font-medium w-[180px]">Timestamp</th>
                                    <th className="p-3 font-medium w-[150px]">Actor</th>
                                    <th className="p-3 font-medium w-[150px]">Action</th>
                                    <th className="p-3 font-medium">Description</th>
                                    <th className="p-3 font-medium w-[100px]">Metadata</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-border">
                                {records.length === 0 ? (
                                    <tr>
                                        <td colSpan={5} className="p-8 text-center text-muted-foreground italic">
                                            {loading ? 'Loading audit trail...' : 'No audit records found'}
                                        </td>
                                    </tr>
                                ) : (
                                    records.map((record) => (
                                        <tr
                                            key={record.audit_id}
                                            className="hover:bg-muted/30 cursor-pointer transition-colors"
                                            onClick={() => setSelectedRecord(record)}
                                            role="button"
                                            tabIndex={0}
                                            onKeyDown={(e) => {
                                                if (e.key === 'Enter' || e.key === ' ') {
                                                    setSelectedRecord(record)
                                                }
                                            }}
                                        >
                                            <td className="p-3 font-mono text-xs text-muted-foreground">
                                                {formatTimestamp(record.timestamp)}
                                            </td>
                                            <td className="p-3">
                                                <div className="flex items-center gap-2">
                                                    <User className="w-3 h-3 text
