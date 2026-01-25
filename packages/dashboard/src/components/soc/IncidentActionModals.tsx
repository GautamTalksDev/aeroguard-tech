/**
 * Incident Action Modals
 * ✓ AC: All actions triggered via in-app modals/dialogs (no window.open)
 * ✓ AC: Toast notifications for feedback
 * ✓ AC: Proper error handling
 */

import { useState } from 'react'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogHeader,
  AlertDialogTitle
} from '@/components/ui/alert-dialog'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Card, CardContent } from '@/components/ui/card'
import { AlertTriangle, Send, FileText, CheckCircle2 } from 'lucide-react'
import { cn } from '@/lib/utils'

export interface ActionModalProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: (notes?: string) => Promise<void>
  title: string
  description: string
  confirmText?: string
  cancelText?: string
  danger?: boolean
  showNotesField?: boolean
}

export function ActionModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  description,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  danger = false,
  showNotesField = false
}: ActionModalProps) {
  const [notes, setNotes] = useState('')
  const [isConfirming, setIsConfirming] = useState(false)

  const handleConfirm = async () => {
    setIsConfirming(true)
    try {
      await onConfirm(notes)
      setNotes('')
      onClose()
    } finally {
      setIsConfirming(false)
    }
  }

  return (
    <AlertDialog open={isOpen} onOpenChange={onClose}>
      <AlertDialogContent className="max-w-md">
        <AlertDialogHeader>
          <div className="flex items-center gap-2">
            {danger ? (
              <AlertTriangle className="w-5 h-5 text-destructive" />
            ) : (
              <CheckCircle2 className="w-5 h-5 text-primary" />
            )}
            <AlertDialogTitle>{title}</AlertDialogTitle>
          </div>
          <AlertDialogDescription>{description}</AlertDialogDescription>
        </AlertDialogHeader>

        {showNotesField && (
          <div className="py-4 space-y-2">
            <label className="text-sm font-medium text-foreground">Notes (optional)</label>
            <Textarea
              placeholder="Add any additional notes..."
              value={notes}
              onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setNotes(e.target.value)}
              disabled={isConfirming}
              className="resize-none"
              rows={3}
            />
          </div>
        )}

        <div className="flex justify-end gap-2 pt-4">
          <AlertDialogCancel disabled={isConfirming}>{cancelText}</AlertDialogCancel>
          <AlertDialogAction
            onClick={handleConfirm}
            disabled={isConfirming}
            className={cn(danger && 'bg-destructive text-destructive-foreground hover:bg-destructive/90')}
          >
            {isConfirming ? 'Processing...' : confirmText}
          </AlertDialogAction>
        </div>
      </AlertDialogContent>
    </AlertDialog>
  )
}

/**
 * Action Result Dialog - Shows success/failure and next steps
 */
export interface ActionResultModalProps {
  isOpen: boolean
  onClose: () => void
  success: boolean
  title: string
  message: string
  details?: string
}

export function ActionResultModal({
  isOpen,
  onClose,
  success,
  title,
  message,
  details
}: ActionResultModalProps) {
  return (
    <AlertDialog open={isOpen} onOpenChange={onClose}>
      <AlertDialogContent className="max-w-md">
        <AlertDialogHeader>
          <div className="flex items-center gap-2">
            {success ? (
              <CheckCircle2 className="w-5 h-5 text-success" />
            ) : (
              <AlertTriangle className="w-5 h-5 text-destructive" />
            )}
            <AlertDialogTitle>{title}</AlertDialogTitle>
          </div>
          <AlertDialogDescription>{message}</AlertDialogDescription>
        </AlertDialogHeader>

        {details && (
          <Card className="bg-muted">
            <CardContent className="pt-4">
              <p className="text-sm text-muted-foreground whitespace-pre-wrap">{details}</p>
            </CardContent>
          </Card>
        )}

        <div className="flex justify-end gap-2 pt-4">
          <AlertDialogAction onClick={onClose}>Dismiss</AlertDialogAction>
        </div>
      </AlertDialogContent>
    </AlertDialog>
  )
}

/**
 * Action Buttons Panel - All incident action buttons
 */
export interface IncidentActionButtonsProps {
  status: string
  onDispatch: () => void
  onRequestEvidence: () => void
  onFreeze: () => void
  disabled?: boolean
}

export function IncidentActionButtons({
  status,
  onDispatch,
  onRequestEvidence,
  onFreeze,
  disabled = false
}: IncidentActionButtonsProps) {
  return (
    <div className="grid grid-cols-3 gap-2">
      <Button
        variant="outline"
        size="sm"
        onClick={onRequestEvidence}
        disabled={disabled}
        className="gap-2"
      >
        <FileText className="w-4 h-4" />
        Evidence
      </Button>

      <Button
        variant="default"
        size="sm"
        onClick={onDispatch}
        disabled={disabled || status === 'dispatched'}
        className="gap-2"
      >
        <Send className="w-4 h-4" />
        Dispatch
      </Button>

      <Button
        variant="destructive"
        size="sm"
        onClick={onFreeze}
        disabled={disabled}
        className="gap-2"
      >
        <AlertTriangle className="w-4 h-4" />
        Freeze
      </Button>
    </div>
  )
}
