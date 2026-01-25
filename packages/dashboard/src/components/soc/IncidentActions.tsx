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
  const [loading, setLoading] = useState<string | null>(null)

  const incidentId = incident.id || incident.incident_id || ''

  const createLogEntry = (
    action: string,
    reasoning: string,
    isDemo: boolean = false
  ): DecisionLogEntry => {
    return {
      log_id: `log_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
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

  const handleDispatch = async () => {
    setLoading('dispatch')
    const logEntry = createLogEntry('dispatch_responder', 'Responder dispatched to incident location')
    
    // Optimistic UI update
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await dispatchAction(incidentId)
        toast.success('Responder dispatched successfully', {
          description: 'The responder has been notified and is en route.'
        })
      } else {
        // Demo mode
        await new Promise(resolve => setTimeout(resolve, 500))
        toast.success('Demo Mode: Responder dispatch mocked', {
          description: 'In production, this would dispatch a responder to the incident location.'
        })
      }
      setDispatchOpen(false)
    } catch (error: any) {
      // If API fails, show demo mode message
      const errorMsg = error.message || 'API endpoint unreachable'
      toast.info('Demo Mode: Action executed (mocked)', {
        description: `Backend endpoint unavailable. Action logged locally: ${errorMsg}`
      })
      // Update log entry to indicate demo mode
      const demoLogEntry = createLogEntry('dispatch_responder', 'mocked action executed', true)
      onActionComplete?.(demoLogEntry)
    } finally {
      setLoading(null)
    }
  }

  const handleRequestEvidence = async () => {
    setLoading('request-evidence')
    const logEntry = createLogEntry('request_evidence', 'Requested additional evidence for investigation')
    
    // Optimistic UI update
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await requestEvidenceAction(incidentId)
        toast.success('Evidence request submitted', {
          description: 'The system will collect additional evidence for this incident.'
        })
      } else {
        // Demo mode
        await new Promise(resolve => setTimeout(resolve, 500))
        toast.success('Demo Mode: Evidence request mocked', {
          description: 'In production, this would trigger evidence collection workflows.'
        })
      }
      setRequestEvidenceOpen(false)
    } catch (error: any) {
      const errorMsg = error.message || 'API endpoint unreachable'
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
    if (freezeConfirmText !== 'FREEZE') {
      toast.error('Confirmation required', {
        description: 'Please type "FREEZE" exactly to confirm this action.'
      })
      return
    }

    setLoading('freeze')
    const logEntry = createLogEntry('freeze_donation_flow', 'Donation flow frozen based on consensus verification')
    
    // Optimistic UI update
    onActionComplete?.(logEntry)

    try {
      if (useLiveAPI) {
        await freezeAction(incidentId)
        toast.success('Donation flow frozen', {
          description: 'The donation flow has been successfully frozen based on system consensus.'
        })
      } else {
        // Demo mode
        await new Promise(resolve => setTimeout(resolve, 500))
        toast.success('Demo Mode: Freeze action mocked', {
          description: 'In production, this would freeze the donation flow on-chain.'
        })
      }
      setFreezeOpen(false)
      setFreezeConfirmText('')
    } catch (error: any) {
      const errorMsg = error.message || 'API endpoint unreachable'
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

  return (
    <>
      <div className="space-y-3">
        {/* Dispatch Responder - Primary */}
        <Button
          onClick={() => setDispatchOpen(true)}
          className="w-full"
          size="lg"
          disabled={loading !== null}
        >
          {loading === 'dispatch' ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Dispatching...
            </>
          ) : (
            <>
              <Send className="w-4 h-4 mr-2" />
              Dispatch Responder
            </>
          )}
        </Button>

        {/* Request Evidence - Secondary */}
        <Button
          onClick={() => setRequestEvidenceOpen(true)}
          variant="secondary"
          className="w-full"
          size="lg"
          disabled={loading !== null}
        >
          {loading === 'request-evidence' ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Requesting...
            </>
          ) : (
            <>
              <FileSearch className="w-4 h-4 mr-2" />
              Request Evidence
            </>
          )}
        </Button>

        {/* Freeze Donation Flow - Destructive */}
        <Button
          onClick={() => setFreezeOpen(true)}
          variant="destructive"
          className="w-full"
          size="lg"
          disabled={loading !== null || !canFreeze}
        >
          {loading === 'freeze' ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Freezing...
            </>
          ) : (
            <>
              <Shield className="w-4 h-4 mr-2" />
              Freeze Donation Flow
            </>
          )}
        </Button>
        {!canFreeze && decisionBundle && (
          <p className="text-xs text-muted-foreground text-center">
            Freeze requires consensus agreement
          </p>
        )}
      </div>

      {/* Dispatch Modal */}
      <Dialog open={dispatchOpen} onOpenChange={setDispatchOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Dispatch Responder</DialogTitle>
            <DialogDescription>
              This will notify and dispatch a responder to the incident location.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div>
              <Label className="text-sm font-medium">Incident</Label>
              <p className="text-sm text-muted-foreground mt-1">{incident.title}</p>
            </div>
            <div>
              <Label className="text-sm font-medium">Location</Label>
              <p className="text-sm text-muted-foreground mt-1">
                {incident.location?.label || 
                 (incident.location && incident.location.lat && incident.location.lng 
                   ? `${incident.location.lat.toFixed(4)}, ${incident.location.lng.toFixed(4)}` 
                   : 'Location not specified')}
              </p>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDispatchOpen(false)} disabled={loading !== null}>
              Cancel
            </Button>
            <Button onClick={handleDispatch} disabled={loading !== null}>
              {loading === 'dispatch' ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Dispatching...
                </>
              ) : (
                'Confirm Dispatch'
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Request Evidence Modal */}
      <Dialog open={requestEvidenceOpen} onOpenChange={setRequestEvidenceOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Request Evidence</DialogTitle>
            <DialogDescription>
              Request additional evidence to aid in the investigation of this incident.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div>
              <Label className="text-sm font-medium">Incident</Label>
              <p className="text-sm text-muted-foreground mt-1">{incident.title}</p>
            </div>
            <div>
              <Label className="text-sm font-medium">Missing Evidence</Label>
              <div className="mt-2 space-y-1">
                {(incident.missing_evidence || []).slice(0, 3).map((item: any, idx: number) => (
                  <div key={idx} className="text-sm text-muted-foreground">
                    • {typeof item === 'string' ? item : item.type || item.description || `Evidence ${idx + 1}`}
                  </div>
                ))}
                {(incident.missing_evidence || []).length === 0 && (
                  <p className="text-sm text-muted-foreground">No specific missing evidence identified</p>
                )}
              </div>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setRequestEvidenceOpen(false)} disabled={loading !== null}>
              Cancel
            </Button>
            <Button variant="secondary" onClick={handleRequestEvidence} disabled={loading !== null}>
              {loading === 'request-evidence' ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Requesting...
                </>
              ) : (
                'Request Evidence'
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Freeze Modal */}
      <Dialog open={freezeOpen} onOpenChange={setFreezeOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-destructive" />
              Freeze Donation Flow
            </DialogTitle>
            <DialogDescription>
              This action will freeze the donation flow. This requires confirmation and consensus verification.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            {/* Consensus Info */}
            {consensus && (
              <div className="p-3 bg-muted rounded-md space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Consensus Status</span>
                  <Badge variant={consensus.modelsAgree ? 'default' : 'destructive'}>
                    {consensus.modelsAgree ? (
                      <CheckCircle2 className="w-3 h-3 mr-1" />
                    ) : (
                      <AlertTriangle className="w-3 h-3 mr-1" />
                    )}
                    {consensus.modelsAgree ? 'Agreed' : 'Disagreed'}
                  </Badge>
                </div>
                {consensus.votes && consensus.votes.length > 0 && (
                  <div className="space-y-1 pt-2 border-t border-border">
                    {consensus.votes.map((vote, idx) => (
                      <div key={idx} className="flex items-center justify-between text-xs">
                        <span className="text-muted-foreground">{vote.model}</span>
                        <div className="flex items-center gap-2">
                          <Badge variant="outline" className="text-xs">
                            {Math.round(vote.confidence * 100)}%
                          </Badge>
                          <span className="text-muted-foreground">{vote.vote}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Confidence Display */}
            {decisionBundle?.incidentAnalysis && (
              <div className="p-3 bg-muted rounded-md">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Confidence</span>
                  <Badge variant="outline">
                    {Math.round(decisionBundle.incidentAnalysis.confidence * 100)}%
                  </Badge>
                </div>
              </div>
            )}

            {/* Confirmation Input */}
            <div className="space-y-2">
              <Label htmlFor="freeze-confirm">
                Type <span className="font-mono font-bold">FREEZE</span> to confirm
              </Label>
              <Input
                id="freeze-confirm"
                value={freezeConfirmText}
                onChange={(e) => setFreezeConfirmText(e.target.value)}
                placeholder="FREEZE"
                disabled={loading !== null}
                className={cn(
                  "font-mono",
                  freezeConfirmText === 'FREEZE' && "border-success"
                )}
              />
              {freezeConfirmText && freezeConfirmText !== 'FREEZE' && (
                <p className="text-xs text-destructive">
                  Please type exactly "FREEZE" to confirm
                </p>
              )}
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => {
              setFreezeOpen(false)
              setFreezeConfirmText('')
            }} disabled={loading !== null}>
              Cancel
            </Button>
            <Button
              variant="destructive"
              onClick={handleFreeze}
              disabled={loading !== null || freezeConfirmText !== 'FREEZE'}
            >
              {loading === 'freeze' ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Freezing...
                </>
              ) : (
                <>
                  <Shield className="w-4 h-4 mr-2" />
                  Confirm Freeze
                </>
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}

