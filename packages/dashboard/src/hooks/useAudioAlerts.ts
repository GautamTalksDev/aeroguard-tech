import { useState, useCallback, useRef, useEffect } from 'react'
import axios from 'axios'
import { toast } from 'sonner'

interface AudioAlertOptions {
    enabled: boolean
    rateLimitMs?: number
}

export function useAudioAlerts(options: AudioAlertOptions = { enabled: true, rateLimitMs: 10000 }) {
    const [isPlaying, setIsPlaying] = useState(false)
    const [lastPlayTime, setLastPlayTime] = useState<number>(0)
    const audioRef = useRef<HTMLAudioElement | null>(null)

    // Initialize audio element
    useEffect(() => {
        audioRef.current = new Audio()
        audioRef.current.addEventListener('ended', () => setIsPlaying(false))
        audioRef.current.addEventListener('error', () => {
            setIsPlaying(false)
            toast.error('Failed to play audio alert')
        })

        return () => {
            if (audioRef.current) {
                audioRef.current.pause()
                audioRef.current = null
            }
        }
    }, [])

    const playAlert = useCallback(async (incidentId: string, force: boolean = false) => {
        if (!options.enabled && !force) {
            console.log('Audio alerts disabled')
            return
        }

        // Rate limiting
        const now = Date.now()
        const timeSinceLastPlay = now - lastPlayTime
        if (timeSinceLastPlay < (options.rateLimitMs || 10000) && !force) {
            console.log(`Rate limited: ${timeSinceLastPlay}ms since last alert`)
            return
        }

        try {
            setIsPlaying(true)

            // Fetch audio from backend
            const response = await axios.post(`/api/v1/audio/generate/${incidentId}`)

            if (response.data.status === 'success') {
                const audioBase64 = response.data.audio_base64
                const audioFormat = response.data.audio_format || 'audio/mpeg'

                // Convert base64 to blob URL
                const audioBlob = base64ToBlob(audioBase64, audioFormat)
                const audioUrl = URL.createObjectURL(audioBlob)

                // Play audio
                if (audioRef.current) {
                    audioRef.current.src = audioUrl
                    await audioRef.current.play()
                    setLastPlayTime(now)

                    // Clean up blob URL after playing
                    audioRef.current.addEventListener('ended', () => {
                        URL.revokeObjectURL(audioUrl)
                    }, { once: true })
                }
            } else if (response.data.status === 'rate_limited') {
                console.log('Server rate limited:', response.data.message)
            }
        } catch (error: any) {
            console.error('Failed to play audio alert:', error)
            setIsPlaying(false)
            if (force) {
                toast.error(`Audio playback failed: ${error.message}`)
            }
        }
    }, [options.enabled, options.rateLimitMs, lastPlayTime])

    return {
        playAlert,
        isPlaying
    }
}

function base64ToBlob(base64: string, mimeType: string): Blob {
    const byteCharacters = atob(base64)
    const byteNumbers = new Array(byteCharacters.length)

    for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i)
    }

    const byteArray = new Uint8Array(byteNumbers)
    return new Blob([byteArray], { type: mimeType })
}
