import React, { useState, useEffect } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Database, Brain, Mic, Coins, Wifi, CheckCircle2, XCircle, Loader2, AlertCircle } from 'lucide-react'
import axios from 'axios'
import { toast } from 'sonner'

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL}/api/v1`
  : 'http://localhost:8000/api/v1'

interface ServiceConfig {
  enabled: boolean
  model?: string
  database?: string
  network?: string
}

interface Config {
  environment: string
  version: string
  services: {
    mongodb: ServiceConfig
    gemini: ServiceConfig
    openrouter: ServiceConfig
    elevenlabs: ServiceConfig
    solana: ServiceConfig
    snowflake: ServiceConfig
  }
  features: {
    real_embeddings: boolean
    websocket: boolean
  }
}

interface TestResult {
  service: string
  status: 'pass' | 'fail'
  message: string
  details?: any
}

export default function SettingsPage() {
  const [config, setConfig] = useState<Config | null>(null)
  const [loading, setLoading] = useState(true)
  const [testResults, setTestResults] = useState<Record<string, TestResult>>({})
  const [testing, setTesting] = useState<Record<string, boolean>>({})

  useEffect(() => {
    fetchConfig()
  }, [])

  const fetchConfig = async () => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_BASE}/settings/config`)
      setConfig(response.data)
    } catch (error) {
      console.error('Failed to fetch config', error)
      toast.error('Failed to load configuration')
    } finally {
      setLoading(false)
    }
  }

  const testService = async (service: string) => {
    setTesting(prev => ({ ...prev, [service]: true }))
    try {
      const response = await axios.post(`${API_BASE}/settings/test/${service}`)
      const result = response.data
      setTestResults(prev => ({ ...prev, [service]: result }))

      if (result.status === 'pass') {
        toast.success(`${service.toUpperCase()}: ${result.message}`)
      } else {
        toast.error(`${service.toUpperCase()}: ${result.message}`)
      }
    } catch (error: any) {
      toast.error(`${service.toUpperCase()} test failed: ${error.message}`)
      setTestResults(prev => ({
        ...prev,
        [service]: {
          service,
          status: 'fail',
          message: error.message
        }
      }))
    } finally {
      setTesting(prev => ({ ...prev, [service]: false }))
    }
  }

  const getStatusIcon = (service: string, enabled: boolean) => {
    const result = testResults[service]
    if (testing[service]) return <Loader2 className="w-5 h-5 animate-spin text-blue-500" />
    if (result) {
      return result.status === 'pass'
        ? <CheckCircle2 className="w-5 h-5 text-success" />
        : <XCircle className="w-5 h-5 text-destructive" />
    }
    return enabled
      ? <CheckCircle2 className="w-5 h-5 text-muted-foreground" />
      : <AlertCircle className="w-5 h-5 text-muted-foreground" />
  }

  if (loading || !config) {
    return (
      <div className="h-full flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    )
  }

  const services = [
    {
      key: 'mongodb',
      name: 'MongoDB',
      icon: Database,
      config: config.services.mongodb,
      description: config.services.mongodb.database || 'Database'
    },
    {
      key: 'gemini',
      name: 'Gemini AI',
      icon: Brain,
      config: config.services.gemini,
      description: config.services.gemini.model || 'LLM Provider'
    },
    {
      key: 'openrouter',
      name: 'OpenRouter',
      icon: Brain,
      config: config.services.openrouter,
      description: config.services.openrouter.model || 'Alternative LLM'
    },
    {
      key: 'elevenlabs',
      name: 'ElevenLabs',
      icon: Mic,
      config: config.services.elevenlabs,
      description: 'Text-to-Speech'
    },
    {
      key: 'solana',
      name: 'Solana',
      icon: Coins,
      config: config.services.solana,
      description: config.services.solana.network || 'Blockchain'
    },
    {
      key: 'websocket',
      name: 'WebSocket',
      icon: Wifi,
      config: { enabled: config.features.websocket },
      description: 'Real-time Updates'
    }
  ]

  return (
    <div className="h-full p-6 bg-background overflow-y-auto">
      <div className="max-w-5xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">System Settings</h1>
            <p className="text-muted-foreground mt-1">Configuration and connectivity status</p>
          </div>
          <div className="text-right">
            <div className="text-sm text-muted-foreground">Environment</div>
            <Badge variant={config.environment === 'production' ? 'default' : 'secondary'} className="text-sm">
              {config.environment.toUpperCase()}
            </Badge>
            <div className="text-xs text-muted-foreground mt-1">v{config.version}</div>
          </div>
        </div>

        {/* Services Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {services.map((service) => {
            const Icon = service.icon
            const result = testResults[service.key]

            return (
              <Card key={service.key} className="relative overflow-hidden">
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-primary/10">
                        <Icon className="w-5 h-5 text-primary" />
                      </div>
                      <div>
                        <CardTitle className="text-lg">{service.name}</CardTitle>
                        <CardDescription className="text-xs">{service.description}</CardDescription>
                      </div>
                    </div>
                    {getStatusIcon(service.key, service.config.enabled)}
                  </div>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground">Status</span>
                    <Badge variant={service.config.enabled ? 'default' : 'secondary'}>
                      {service.config.enabled ? 'Enabled' : 'Mock Mode'}
                    </Badge>
                  </div>

                  {result && (
                    <div className={`p-2 rounded text-xs ${result.status === 'pass'
                        ? 'bg-success/10 text-success border border-success/20'
                        : 'bg-destructive/10 text-destructive border border-destructive/20'
                      }`}>
                      {result.message}
                    </div>
                  )}

                  <Button
                    size="sm"
                    className="w-full"
                    variant="outline"
                    onClick={() => testService(service.key)}
                    disabled={testing[service.key]}
                  >
                    {testing[service.key] ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Testing...
                      </>
                    ) : (
                      `Test ${service.name}`
                    )}
                  </Button>
                </CardContent>
              </Card>
            )
          })}
        </div>

        {/* Features */}
        <Card>
          <CardHeader>
            <CardTitle>Feature Flags</CardTitle>
            <CardDescription>Optional features and capabilities</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex items-center justify-between p-2 rounded hover:bg-muted/30">
                <span className="text-sm font-medium">Real Embeddings</span>
                <Badge variant={config.features.real_embeddings ? 'default' : 'secondary'}>
                  {config.features.real_embeddings ? 'Enabled' : 'Disabled'}
                </Badge>
              </div>
              <div className="flex items-center justify-between p-2 rounded hover:bg-muted/30">
                <span className="text-sm font-medium">WebSocket Streaming</span>
                <Badge variant={config.features.websocket ? 'default' : 'secondary'}>
                  {config.features.websocket ? 'Active' : 'Inactive'}
                </Badge>
              </div>
            </div>
          </CardContent>
        </Card>
export default function SettingsPage() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold mb-4">Settings</h1>
      <p className="text-muted-foreground">Settings page - Coming soon</p>
    </div>
  )
}
  )
}
// Remove the merge conflict marker line entirely
// Line 277 should be deleted if it only contains: >>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
If there's conflicting code around line 277, you need to:

1. Locate the full conflict block (marked by `<<<<<<<`, `=======`, `>>>>>>>`)
2. Choose which version to keep or manually merge both versions
3. Delete all conflict markers

Example of resolving a conflict:
```typescript
// BEFORE (with conflict markers):
<<<<<<< HEAD
const value = oldCode();
=======
const value = newCode();
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

// AFTER (choose one or merge):
const value = newCode();
```

Please share the full conflict block around line 277 for a specific fix.
