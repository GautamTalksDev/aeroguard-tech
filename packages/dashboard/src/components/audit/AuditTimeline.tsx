import React, { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from '@/components/ui/sheet'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Search, Download, Clock, ScanFace, Activity, Code, User } from 'lucide-react'
import { format } from 'date-fns'

interface AuditRecord {
    audit_id: string
    timestamp: string
    action_type: string
    actor: {
        actor_id: string
        actor_type: string
        role?: string
    }
    description: string
    resource?: {
        resource_id: string
        resource_type: string
    }
    metadata?: any
}

interface AuditTimelineProps {
    records: AuditRecord[]
    loading: boolean
    onFilterChange: (filters: any) => void
    onExport: () => void
}

export default function AuditTimeline({ records, loading, onFilterChange, onExport }: AuditTimelineProps) {
    const [selectedRecord, setSelectedRecord] = useState<AuditRecord | null>(null)
    const [search, setSearch] = useState('')
    const [typeFilter, setTypeFilter] = useState<string>('all')

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault()
        onFilterChange({ search, type: typeFilter === 'all' ? undefined : typeFilter })
    }

    const getIconForAction = (action: string) => {
        if (action.includes('ingest')) return <Activity className="w-4 h-4 text-blue-500" />
        if (action.includes('triage')) return <ScanFace className="w-4 h-4 text-purple-500" />
        if (action.includes('dispatch') || action.includes('freeze')) return <Code className="w-4 h-4 text-orange-500" />
        return <Clock className="w-4 h-4 text-gray-500" />
    }

    const getActorLabel = (actor: any) => {
        if (actor.actor_type === 'system') return 'AeroGuard System'
        if (actor.actor_type === 'ai') return 'AI Agent'
        return actor.actor_id
    }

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
                        />
                    </div>
                    <Select value={typeFilter} onValueChange={(val: string) => {
                        setTypeFilter(val)
                        onFilterChange({ search, type: val === 'all' ? undefined : val })
                    }}>
                        <SelectTrigger className="w-[150px] h-9">
                            <SelectValue placeholder="Action Type" />
                        </SelectTrigger>
                        <SelectContent>
                            <SelectItem value="all">All Actions</SelectItem>
                            <SelectItem value="signal_ingest">Ingestion</SelectItem>
                            <SelectItem value="triage_run">Triage</SelectItem>
                            <SelectItem value="incident_update">Updates</SelectItem>
                            <SelectItem value="dispatch">Dispatch</SelectItem>
                        </SelectContent>
                    </Select>
                </form>
                <Button variant="outline" size="sm" onClick={onExport}>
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
                                        >
                                            <td className="p-3 font-mono text-xs text-muted-foreground">
                                                {format(new Date(record.timestamp), 'MMM dd HH:mm:ss')}
                                            </td>
                                            <td className="p-3">
                                                <div className="flex items-center gap-2">
                                                    <User className="w-3 h-3 text-muted-foreground" />
                                                    <span className="font-medium truncate max-w-[120px]" title={record.actor.actor_id}>
                                                        {getActorLabel(record.actor)}
                                                    </span>
                                                </div>
                                            </td>
                                            <td className="p-3">
                                                <Badge variant="outline" className="font-normal flex w-fit items-center gap-1.5">
                                                    {getIconForAction(record.action_type)}
                                                    {record.action_type.replace('_', ' ')}
                                                </Badge>
                                            </td>
                                            <td className="p-3">
                                                <div className="truncate max-w-[400px]" title={record.description}>
                                                    {record.description}
                                                </div>
                                            </td>
                                            <td className="p-3 font-mono text-xs text-muted-foreground">
                                                {Object.keys(record.metadata || {}).length} keys
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </ScrollArea>
            </div>

            {/* Details Sheet */}
            <Sheet open={!!selectedRecord} onOpenChange={(open: boolean) => !open && setSelectedRecord(null)}>
                <SheetContent className="sm:max-w-xl overflow-y-auto">
                    <SheetHeader>
                        <SheetTitle>Audit Record Details</SheetTitle>
                        <SheetDescription className="font-mono text-xs">
                            ID: {selectedRecord?.audit_id}
                        </SheetDescription>
                    </SheetHeader>

                    {selectedRecord && (
                        <div className="mt-6 space-y-6">
                            <div className="space-y-1">
                                <h4 className="text-sm font-medium text-muted-foreground">Timestamp</h4>
                                <div className="text-sm font-mono bg-muted p-2 rounded">
                                    {selectedRecord.timestamp}
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div className="space-y-1">
                                    <h4 className="text-sm font-medium text-muted-foreground">Actor</h4>
                                    <Card className="p-3 text-sm">
                                        <div className="font-medium">{selectedRecord.actor.actor_id}</div>
                                        <div className="text-xs text-muted-foreground">{selectedRecord.actor.actor_type} | {selectedRecord.actor.role || 'N/A'}</div>
                                    </Card>
                                </div>
                                <div className="space-y-1">
                                    <h4 className="text-sm font-medium text-muted-foreground">Resource</h4>
                                    <Card className="p-3 text-sm">
                                        <div className="font-medium truncate" title={selectedRecord.resource?.resource_id}>
                                            {selectedRecord.resource?.resource_id || 'N/A'}
                                        </div>
                                        <div className="text-xs text-muted-foreground">{selectedRecord.resource?.resource_type || 'System'}</div>
                                    </Card>
                                </div>
                            </div>

                            <div className="space-y-1">
                                <h4 className="text-sm font-medium text-muted-foreground">Action Description</h4>
                                <div className="p-3 bg-muted/30 rounded border border-border text-sm">
                                    {selectedRecord.description}
                                </div>
                            </div>

                            <div className="space-y-1">
                                <h4 className="text-sm font-medium text-muted-foreground">Metadata Payload</h4>
                                <ScrollArea className="h-[300px] w-full rounded-md border bg-muted p-4">
                                    <pre className="text-xs font-mono">
                                        {JSON.stringify(selectedRecord.metadata, null, 2)}
                                    </pre>
                                </ScrollArea>
                            </div>
                        </div>
                    )}
                </SheetContent>
            </Sheet>
        </div>
    )
}
