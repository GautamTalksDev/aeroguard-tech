import React, { createContext, useContext, useState, ReactNode } from 'react'

interface DashboardContextType {
    mode: 'live' | 'demo'
    setMode: (mode: 'live' | 'demo') => void
    searchValue: string
    setSearchValue: (value: string) => void
    severityFilter: string | undefined
    setSeverityFilter: (value: string | undefined) => void
    statusFilter: string | undefined
    setStatusFilter: (value: string | undefined) => void
}

const DashboardContext = createContext<DashboardContextType | undefined>(undefined)

export function DashboardProvider({ children }: { children: ReactNode }) {
    const [mode, setMode] = useState<'live' | 'demo'>('live')
    const [searchValue, setSearchValue] = useState('')
    const [severityFilter, setSeverityFilter] = useState<string>()
    const [statusFilter, setStatusFilter] = useState<string>()

    return (
        <DashboardContext.Provider
            value={{
                mode,
                setMode,
                searchValue,
                setSearchValue,
                severityFilter,
                setSeverityFilter,
                statusFilter,
                setStatusFilter,
            }}
        >
            {children}
        </DashboardContext.Provider>
    )
}

export function useDashboard() {
    const context = useContext(DashboardContext)
    if (context === undefined) {
        throw new Error('useDashboard must be used within a DashboardProvider')
    }
    return context
}
