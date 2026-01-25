import { useEffect, useRef, useState, useCallback } from 'react'

interface WebSocketMessage {
  event_type: string
  incident_id?: string
  audit_id?: string
  timestamp?: string
  data?: any
  status?: string
  mode?: string
  error?: string
}

interface UseWebSocketReturn {
  isConnected: boolean
  lastMessage: WebSocketMessage | null
  mode: string
  reconnectAttempts: number
  maxAttemptsReached: boolean
}

// Check health endpoint before connecting
async function checkHealth(): Promise<boolean> {
  try {
    const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
    const isDev = import.meta.env.DEV
    const baseUrl = isDev ? `${protocol}//localhost:8000` : window.location.origin
    const response = await fetch(`${baseUrl}/api/v1/health`, {
      method: 'GET',
      signal: AbortSignal.timeout(5000), // 5 second timeout
    })
    return response.ok
  } catch (error) {
    return false
  }
}

export function useWebSocket(url?: string): UseWebSocketReturn {
  // Use environment variable for WebSocket URL, fallback to default
  if (!url) {
    if (import.meta.env.VITE_WS_URL) {
      url = import.meta.env.VITE_WS_URL
    } else {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const isDev = import.meta.env.DEV
      if (isDev) {
        url = `${protocol}//localhost:8000/ws`
      } else {
        const host = window.location.host
        url = `${protocol}//${host}/ws`
      }
    }
  }
  
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)
  const [mode, setMode] = useState<string>('unknown')
  const [reconnectAttempts, setReconnectAttempts] = useState(0)
  const [maxAttemptsReached, setMaxAttemptsReached] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>()
  const healthCheckRef = useRef<boolean>(false)
  const reconnectAttemptsRef = useRef<number>(0)

  const MAX_RECONNECT_ATTEMPTS = 5

  const connect = useCallback(async () => {
    if (!url) return

    // Check if max attempts already reached
    if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
      setMaxAttemptsReached(true)
      return
    }

    // Check health before connecting
    if (!healthCheckRef.current) {
      const isHealthy = await checkHealth()
      if (!isHealthy) {
        reconnectAttemptsRef.current += 1
        setReconnectAttempts(reconnectAttemptsRef.current)
        if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
          setMaxAttemptsReached(true)
        }
        return
      }
      healthCheckRef.current = true
      }

      try {
      const ws = new WebSocket(url)
        wsRef.current = ws

        ws.onopen = () => {
          setIsConnected(true)
        reconnectAttemptsRef.current = 0
        setReconnectAttempts(0)
        setMaxAttemptsReached(false)
        healthCheckRef.current = true
        }

        ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data)
            setLastMessage(message)
            
            if (message.status === 'connected' || message.status === 'ready') {
              setMode(message.mode || 'unknown')
            }
          } catch (e) {
          // Silent error - invalid message format
        }
          }

      ws.onerror = () => {
        // Silent error handling
        }

        ws.onclose = () => {
          setIsConnected(false)
        healthCheckRef.current = false
        
        reconnectAttemptsRef.current += 1
        setReconnectAttempts(reconnectAttemptsRef.current)
        
        if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
          setMaxAttemptsReached(true)
          return
        }
          
        // Exponential backoff: 1s, 2s, 4s, 8s, 16s
        const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current - 1), 16000)
          
            reconnectTimeoutRef.current = setTimeout(() => {
              connect()
        }, delay)
        }
      } catch (error) {
        setIsConnected(false)
      healthCheckRef.current = false
      
      reconnectAttemptsRef.current += 1
      setReconnectAttempts(reconnectAttemptsRef.current)
      
      if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
        setMaxAttemptsReached(true)
      } else {
        const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current - 1), 16000)
          reconnectTimeoutRef.current = setTimeout(() => {
            connect()
        }, delay)
      }
    }
  }, [url])

  useEffect(() => {
    if (!url) return

    // Initial health check before connecting
    checkHealth().then(isHealthy => {
      if (isHealthy) {
    connect()
      } else {
        reconnectAttemptsRef.current = 1
        setReconnectAttempts(1)
      }
    })

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [url, connect])

  return { isConnected, lastMessage, mode, reconnectAttempts, maxAttemptsReached }
}
