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

<header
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
<button className="flex items-center gap-2 px-3 py-2 rounded-md hover:bg-accent transition-colors">
  <Filter className="w-4 h-4" />
</button>
{showFilters && (
  <button
    onClick={() => setShowFilters(false)}
    className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-gray-900"
  >
    Hide Filters
    {(severityFilter || statusFilter) && (
      <span className="ml-1 px-1.5 py-0.5 bg-primary text-primary-foreground text-xs rounded-full">
        {(severityFilter ? 1 : 0) + (statusFilter ? 1 : 0)}
      </span>
    )}
  </button>
)}

          {showFilters && (
```

If the error persists, check that all JSX tags are properly closed and that there are no unclosed braces `{` or `(` earlier in the file.
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center gap-2 px-3 py-2 rounded-md hover:bg-accent"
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
<div
onClick={() => setShowDiagnostics(true)}
          className="flex items-center gap-2 px-3 py-1.5 bg-background border border-border rounded-full hover:bg-muted transition-colors cursor-pointer"
        >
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
I need to see the actual code around line 204 to identify the missing closing parenthesis. Please provide the code context from approximately line 190-210 of the Topbar.tsx file.

Common causes of TS1005 (')' expected):
I don't have access to the file content. Please share the code snippet around line 207 of `packages/dashboard/src/components/layout/Topbar.tsx` (including a few lines before and after), and I'll provide the corrected lines immediately.

return (
  <div className="topbar">
    {/* your JSX content */}
  </div>
);
Without seeing the actual code, the error typically means a JSX tag is not properly closed. Check line 211 and surrounding lines for:
- Missing closing `>` on an opening tag
- Mismatched opening/closing tags
- Unclosed self-closing tags that should use `/>`

Please share the code snippet around line 211 for a precise fix.
