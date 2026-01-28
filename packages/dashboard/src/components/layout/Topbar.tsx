import { useState, useRef, useEffect } from 'react'
import { Search, Filter, Activity } from 'lucide-react'
import { useWebSocket } from '@/hooks/useWebSocket'
import DiagnosticsDrawer from './DiagnosticsDrawer'
import { cn } from '@/lib/utils'

interface TopbarProps {
  mode: 'live' | 'demo'
  onModeChange?: (mode: 'live' | 'demo') => void
  searchValue?: string
  onSearchChange?: (value: string) => void
  severityFilter?: string
  onSeverityFilterChange?: (value: string) => void
  statusFilter?: string
  onStatusFilterChange?: (value: string) => void
}

export default function Topbar({
  mode,
  onModeChange,
  searchValue = '',
  onSearchChange,
  severityFilter,
  onSeverityFilterChange,
  statusFilter,
  onStatusFilterChange,
}: TopbarProps) {
  const { isConnected, mode: wsMode, maxAttemptsReached } = useWebSocket()
  const [apiStatus, setApiStatus] = useState<'online' | 'offline'>('online')
  const [showFilters, setShowFilters] = useState(false)
  const [showDiagnostics, setShowDiagnostics] = useState(false)
  const filtersRef = useRef<HTMLDivElement>(null)

  // Close filters when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (filtersRef.current && !filtersRef.current.contains(event.target as Node)) {
        setShowFilters(false)
      }
    }

    if (showFilters) {
      document.addEventListener('mousedown', handleClickOutside)
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [showFilters])

  // Check API status (simplified - in real app, would poll /health)
  // For now, assume online if WebSocket is connected
  const isApiOnline = isConnected || apiStatus === 'online'

  const severityOptions = [
    { value: '', label: 'All Severities' },
    { value: 'low', label: 'Low' },
    { value: 'medium', label: 'Medium' },
    { value: 'high', label: 'High' },
    { value: 'critical', label: 'Critical' },
  ]

  const statusOptions = [
    { value: '', label: 'All Statuses' },
    { value: 'new', label: 'New' },
    { value: 'triaging', label: 'Triaging' },
    { value: 'dispatched', label: 'Dispatched' },
    { value: 'resolved', label: 'Resolved' },
    { value: 'flagged', label: 'Flagged' },
  ]

  return (
<<<<<<< HEAD
    <header
=======
    <header 
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
      className="h-16 bg-panel border-b border-border flex items-center justify-between px-4 lg:px-6 fixed top-0 left-0 lg:left-64 right-0 z-30"
      role="banner"
    >
      <div className="flex items-center gap-4 flex-1">
        {/* Search */}
        <div className="relative w-48 lg:w-64">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search incidents..."
            value={searchValue}
            onChange={(e) => onSearchChange?.(e.target.value)}
            aria-label="Search incidents"
            className="w-full pl-10 pr-4 py-2 bg-background border border-border rounded-md text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 focus:ring-offset-background transition-all duration-200"
          />
        </div>

        {/* Filters */}
        <div className="relative flex items-center gap-2" ref={filtersRef}>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={cn(
              "flex items-center gap-2 px-3 py-2 rounded-md text-sm font-medium transition-colors",
              showFilters || severityFilter || statusFilter
                ? "bg-accent text-accent-foreground"
                : "bg-background text-muted-foreground hover:bg-muted hover:text-foreground border border-border"
            )}
          >
            <Filter className="w-4 h-4" />
            <span>Filters</span>
            {(severityFilter || statusFilter) && (
              <span className="ml-1 px-1.5 py-0.5 bg-primary text-primary-foreground text-xs rounded-full">
                {(severityFilter ? 1 : 0) + (statusFilter ? 1 : 0)}
              </span>
            )}
          </button>

          {showFilters && (
            <div className="absolute top-full left-0 mt-2 bg-panel border border-border rounded-md shadow-lg p-4 flex gap-4 z-50 min-w-[300px]">
              {/* Severity Filter */}
              <div className="flex flex-col gap-2">
                <label className="text-xs font-medium text-muted-foreground">Severity</label>
                <select
                  value={severityFilter || ''}
                  onChange={(e) => onSeverityFilterChange?.(e.target.value || undefined)}
                  className="px-3 py-1.5 bg-background border border-border rounded-md text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                >
                  {severityOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Status Filter */}
              <div className="flex flex-col gap-2">
                <label className="text-xs font-medium text-muted-foreground">Status</label>
                <select
                  value={statusFilter || ''}
                  onChange={(e) => onStatusFilterChange?.(e.target.value || undefined)}
                  className="px-3 py-1.5 bg-background border border-border rounded-md text-sm text-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                >
                  {statusOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="flex items-center gap-4">
        {/* System Status Pill */}
        <div
          onClick={() => setShowDiagnostics(true)}
          className="flex items-center gap-2 px-3 py-1.5 bg-background border border-border rounded-full hover:bg-muted transition-colors cursor-pointer"
        >
          <div className="flex items-center gap-2">
            {/* API Status */}
            <div className="flex items-center gap-1.5">
              <div
                className={cn(
                  "w-2 h-2 rounded-full",
                  isApiOnline ? "bg-success" : "bg-destructive"
                )}
              />
              <span className="text-xs font-medium text-muted-foreground">API</span>
            </div>

            {/* WebSocket Status */}
            <div className="flex items-center gap-1.5">
              <div
                className={cn(
                  "w-2 h-2 rounded-full",
                  maxAttemptsReached ? "bg-destructive animate-pulse" : isConnected ? "bg-success" : "bg-destructive"
                )}
              />
              <span className="text-xs font-medium text-muted-foreground">WS</span>
            </div>

            {/* Mode */}
            <div className="flex items-center gap-1.5 ml-2 pl-2 border-l border-border">
              <span className="text-xs font-medium text-muted-foreground">Mode:</span>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  onModeChange?.(mode === 'live' ? 'demo' : 'live')
                }}
                className={cn(
                  "text-xs font-semibold px-2 py-0.5 rounded transition-colors",
                  mode === 'live'
                    ? "bg-success text-success-foreground"
                    : "bg-muted text-muted-foreground"
                )}
              >
                {mode === 'live' ? 'Live' : 'Demo'}
              </button>
            </div>

            {/* Diagnostics Icon */}
            <div className="ml-2 pl-2 border-l border-border">
              <Activity className="w-3 h-3 text-muted-foreground" />
            </div>
          </div>
        </div>

        <DiagnosticsDrawer open={showDiagnostics} onOpenChange={setShowDiagnostics} />

        {/* User Badge */}
        <div className="flex items-center gap-2 px-3 py-1.5 bg-accent text-accent-foreground rounded-full">
          <div className="w-6 h-6 rounded-full bg-primary flex items-center justify-center text-xs font-semibold">
            DA
          </div>
          <span className="text-sm font-medium">Demo Analyst</span>
        </div>
      </div>
    </header>
  )
}

