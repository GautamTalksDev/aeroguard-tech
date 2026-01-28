import { Link, useLocation } from 'react-router-dom'
import { 
  Shield, 
  AlertTriangle, 
  Activity, 
  FileText, 
  Settings,
  LayoutDashboard
} from 'lucide-react'
import { cn } from '@/lib/utils'

interface NavItem {
  label: string
  path: string
  icon: React.ComponentType<{ className?: string }>
}

const navItems: NavItem[] = [
  { label: 'SOC', path: '/', icon: Shield },
  { label: 'Incidents', path: '/incidents', icon: AlertTriangle },
  { label: 'Triage', path: '/triage', icon: Activity },
  { label: 'Audit', path: '/audit', icon: FileText },
  { label: 'Settings', path: '/settings', icon: Settings },
]

export default function Sidebar() {
  const location = useLocation()

  return (
    <aside 
      className="w-64 bg-panel border-r border-border flex flex-col h-screen fixed left-0 top-0 z-40 hidden lg:flex"
      role="navigation"
      aria-label="Main navigation"
    >
      {/* Logo/Brand */}
      <div className="h-16 border-b border-border flex items-center px-6">
        <div className="flex items-center gap-2">
          <Shield className="w-6 h-6 text-primary" />
          <span className="text-lg font-semibold text-foreground">AeroGuard</span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = location.pathname === item.path || 
            (item.path === '/' && location.pathname === '/')
          
          return (
            <Link
              key={item.path}
              to={item.path}
              aria-current={isActive ? 'page' : undefined}
              className={cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-all duration-200",
                "focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
                isActive
                  ? "bg-accent text-accent-foreground"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <Icon className="w-5 h-5" aria-hidden="true" />
              <span>{item.label}</span>
            </Link>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-border px-6 py-4">
        <div className="text-xs text-muted-foreground">
          <div className="font-medium text-foreground mb-1">AeroGuard SOC</div>
          <div>Version 1.0.0</div>
        </div>
      </div>
    </aside>
  )
}

