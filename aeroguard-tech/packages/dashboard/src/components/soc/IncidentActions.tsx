import React, { useState } from 'react'
import { Incident, DecisionBundle, DecisionLogEntry } from '@/types/soc'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { toast } from 'sonner'
import { Send, FileSearch, Shield, Loader2, AlertTriangle, CheckCircle2 } from 'lucide-react'
import { dispatchAction, freezeAction, requestEvidenceAction } from '@/lib/api'
import { cn } from '@/lib/utils'

interface IncidentActionsProps {
  incident: Incident
  decisionBundle?: DecisionBundle | null
  useLiveAPI?: boolean
  onActionComplete?: (logEntry: DecisionLogEntry) => void
}

type LoadingState = 'dispatch' | 'request-evidence' | 'freeze' | null

const FREEZE_CONFIRMATION_TEXT = 'FREEZE'
const API_TIMEOUT_MS = 500
const LOG_ID_PREFIX = 'log_'

export default function IncidentActions({
  incident,
  decisionBundle,
  useLiveAPI = false,
  onActionComplete
}: IncidentActionsProps) {
  const [dispatchOpen, setDispatchOpen] = useState(false)
  const [requestEvidenceOpen, setRequestEvidenceOpen] = useState(false)
  const [freezeOpen, setFreezeOpen] = useState(false)
  const [freezeConfirmText, setFreezeConfirmText] = useState('')
  const [loading, setLoading] = useState<LoadingState>(null)

  const incidentId = incident.id || incident.incident_id || ''

  const createLogEntry = (
    action: string,
    reasoning: string,
    isDemo: boolean = false
  ): DecisionLogEntry => {
    return {
      log_id: `${LOG_ID_PREFIX}${Date.now()}_${Math.random().toString(36).substring(2, 11)}`,
      timestamp: new Date().toISOString(),
      decision: action,
      actor: {
        actor_id: 'demo_analyst',
        actor_type: 'analyst'
      },
      reasoning: isDemo ? `Demo Mode: ${reasoning}` : reasoning,
      confidence: decisionBundle?.incidentAnalysis?.confidence || incident.confidence || 0.7,
      metadata: {
        demo_mode: isDemo,
        incident_id: incidentId
      }
    }
  }

  const handleApiError = (error: unknown): string => {
    if (error instanceof Error) {
      return error.message
    }
    return 'API endpoint unreachable'
  }

  const handleDispatch = async () => {
    setLoading('dispatch')
    const logEntry = createLogEntry('dispatch_responder', 'Responder dispatched to incident location')
    
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await dispatchAction(incidentId)
        toast.success('Responder dispatched successfully', {
          description: 'The responder has been notified and is en route.'
        })
      } else {
        await new Promise(resolve => setTimeout(resolve, API_TIMEOUT_MS))
        toast.success('Demo Mode: Responder dispatch mocked', {
          description: 'In production, this would dispatch a responder to the incident location.'
        })
      }
      setDispatchOpen(false)
    } catch (error) {
      const errorMsg = handleApiError(error)
      toast.info('Demo Mode: Action executed (mocked)', {
        description: `Backend endpoint unavailable. Action logged locally: ${errorMsg}`
      })
      const demoLogEntry = createLogEntry('dispatch_responder', 'mocked action executed', true)
      onActionComplete?.(demoLogEntry)
    } finally {
      setLoading(null)
    }
  }

  const handleRequestEvidence = async () => {
    setLoading('request-evidence')
    const logEntry = createLogEntry('request_evidence', 'Requested additional evidence for investigation')
    
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await requestEvidenceAction(incidentId)
        toast.success('Evidence request submitted', {
          description: 'The system will collect additional evidence for this incident.'
        })
      } else {
        await new Promise(resolve => setTimeout(resolve, API_TIMEOUT_MS))
        toast.success('Demo Mode: Evidence request mocked', {
          description: 'In production, this would trigger evidence collection workflows.'
        })
      }
      setRequestEvidenceOpen(false)
    } catch (error) {
      const errorMsg = handleApiError(error)
      toast.info('Demo Mode: Action executed (mocked)', {
        description: `Backend endpoint unavailable. Action logged locally: ${errorMsg}`
      })
      const demoLogEntry = createLogEntry('request_evidence', 'mocked action executed', true)
      onActionComplete?.(demoLogEntry)
    } finally {
      setLoading(null)
    }
  }

  const handleFreeze = async () => {
    if (freezeConfirmText !== FREEZE_CONFIRMATION_TEXT) {
      toast.error('Confirmation required', {
        description: `Please type "${FREEZE_CONFIRMATION_TEXT}" exactly to confirm this action.`
      })
      return
    }

    setLoading('freeze')
    const logEntry = createLogEntry('freeze_donation_flow', 'Donation flow frozen based on consensus verification')
    
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await freezeAction(incidentId)
        toast.success('Donation flow frozen', {
          description: 'The donation flow has been successfully frozen based on system consensus.'
        })
      } else {
        await new Promise(resolve => setTimeout(resolve, API_TIMEOUT_MS))
        toast.success('Demo Mode: Freeze action mocked', {
          description: 'In production, this would freeze the donation flow on-chain.'
        })
      }
      setFreezeOpen(false)
      setFreezeConfirmText('')
    } catch (error) {
      const errorMsg = handleApiError(error)
      toast.info('Demo Mode: Action executed (mocked)', {
        description: `Backend endpoint unavailable. Action logged locally: ${errorMsg}`
      })
      const demoLogEntry = createLogEntry('freeze_donation_flow', 'mocked action executed', true)
      onActionComplete?.(demoLogEntry)
    } finally {
      setLoading(null)
    }
  }

  const consensus = decisionBundle?.consensus
  const canFreeze = decisionBundle?.recommendedAction === 'freeze_donation_flow' && consensus?.modelsAgree

  const formatLocation = (): string => {
    if (incident.location?.label) {
      return incident.location.label
    }
    if (incident.location?.lat !== undefined && incident.location?.lng !== undefined) {
      return `${incident.location.lat.toFixed(4)}, ${incident.location.lng.toFixed(4)}`
    }
    return 'Location not specified'
  }

  const formatMissingEvidence = (item: unknown): string => {
    if (typeof item === 'string') {
      return item
    }
    if (typeof item === 'object' && item !== null) {
      const obj = item as Record<string, unknown>
      return (obj.type as string) || (obj.description as string) || 'Evidence item'
    }
    return 'Evidence item'
  }

  return (
    <>
      <div className="space-y-3">
        <Button
          onClick={() => setDispatchOpen(true)}
          className="w-full"
          size="lg"
          disabled={loading !== null}
        >
          {loading === 'dispatch' ? (
            <>
              <Loader2
