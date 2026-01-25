import { useState, ReactNode } from 'react'
import Sidebar from './Sidebar'
import Topbar from './Topbar'
import ProofDrawer from './ProofDrawer'

interface AppShellProps {
  children: ReactNode
}

export default function AppShell({ children }: AppShellProps) {
  const [mode, setMode] = useState<'live' | 'demo'>('live')
  const [searchValue, setSearchValue] = useState('')
  const [severityFilter, setSeverityFilter] = useState<string>()
  const [statusFilter, setStatusFilter] = useState<string>()

  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <div className="flex-1 flex flex-col lg:ml-64">
        <Topbar
          mode={mode}
          onModeChange={setMode}
          searchValue={searchValue}
          onSearchChange={setSearchValue}
          severityFilter={severityFilter}
          onSeverityFilterChange={setSeverityFilter}
          statusFilter={statusFilter}
          onStatusFilterChange={setStatusFilter}
        />
        <main className="flex-1 overflow-auto mt-16 lg:mt-16" role="main">
          {children}
        </main>
      </div>
      <ProofDrawer mode={mode} />
    </div>
  )
}

