import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Toaster } from '@/components/ui/sonner'
import AppShell from './components/layout/AppShell'
import SOCDashboard from './components/soc/SOCDashboard'
import EngineConsole from './components/EngineConsole'
import IncidentsPage from './components/pages/IncidentsPage'
import TriagePage from './components/pages/TriagePage'
import AuditPage from './components/pages/AuditPage'
import SettingsPage from './components/pages/SettingsPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
      refetchOnWindowFocus: false,
      refetchOnReconnect: false,
      staleTime: 30000, // 30 seconds
    },
  },
})

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter
        future={{
          v7_startTransition: true,
          v7_relativeSplatPath: true
        }}
      >
        <AppShell>
          <Routes>
            <Route path="/" element={<SOCDashboard />} />
            <Route path="/incidents" element={<IncidentsPage />} />
            <Route path="/triage" element={<TriagePage />} />
            <Route path="/audit" element={<AuditPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/internal/engine-console" element={<EngineConsole />} />
          </Routes>
        </AppShell>
        <Toaster />
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App

