import React from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { AlertTriangle, CheckCircle2, HelpCircle, BrainCircuit, ArrowRight, Play } from 'lucide-react'
import { cn } from '@/lib/utils'

interface TriageResultProps {
    result: any
    loading?: boolean
    onRunTriage: () => void
    onRequestEvidence: (types: string[]) => void
    hasStagedSignals: boolean
}

export default function TriageResult({
    result,
    loading,
    onRunTriage,
    onRequestEvidence,
    hasStagedSignals
}: TriageResultProps) {

    if (!result && !loading) {
        return (
            <Card className="h-full flex items-center justify-center p-6 bg-muted/10 border-dashed">
                <div className="text-center max-w-xs">
                    <BrainCircuit className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                    <h3 className="text-lg font-medium mb-2">Ready for Analysis</h3>
                    <p className="text-sm text-muted-foreground mb-6">
                        Add signals to the ingest panel and run triage to generate AI analysis.
                    </p>
                    <Button size="lg" onClick={onRunTriage} disabled={!hasStagedSignals}>
                        <Play className="w-4 h-4 mr-2" />
                        Run Triage Agent
                    </Button>
                </div>
            </Card>
        )
    }

    if (loading) {
        return (
            <Card className="h-full p-6 flex flex-col items-center justify-center space-y-6">
                <div className="relative w-16 h-16">
                    <div className="absolute inset-0 rounded-full border-4 border-muted"></div>
                    <div className="absolute inset-0 rounded-full border-4 border-primary border-t-transparent animate-spin"></div>
                </div>
                <div className="space-y-2 text-center">
                    <h3 className="font-medium animate-pulse">Analyzing Signals...</h3>
                    <p className="text-sm text-muted-foreground max-w-xs">
                        Calculating confidence, identifying patterns, and checking for missing evidence.
                    </p>
                </div>
            </Card>
        )
    }

    const {
        confidence = 0,
        conflict_score = 0,
        hypotheses = [],
        missing_evidence = []
    } = result

    const priorityScore = Math.round(confidence * 100)
    const conflictPct = Math.round(conflict_score * 100)

    return (
        <div className="h-full flex flex-col gap-4 overflow-y-auto pr-2">
            {/* Top Stats */}
            <div className="grid grid-cols-2 gap-4">
                <Card className="p-4 bg-gradient-to-br from-background to-muted/20">
                    <div className="text-sm font-medium text-muted-foreground mb-2">Confidence Score</div>
                    <div className="flex items-end gap-3">
                        <span className={cn(
                            "text-4xl font-bold font-mono",
                            priorityScore < 50 ? "text-destructive" : priorityScore < 80 ? "text-orange-500" : "text-success"
                        )}>
                            {priorityScore}
                        </span>
                        <span className="text-sm text-muted-foreground mb-1">/ 100</span>
                    </div>
                    <Progress value={priorityScore} className="h-1 mt-3" />
                </Card>
                <Card className="p-4">
                    <div className="text-sm font-medium text-muted-foreground mb-2">Conflict Level</div>
                    <div className="flex items-end gap-3">
                        <span className={cn(
                            "text-4xl font-bold font-mono",
                            conflictPct > 50 ? "text-destructive" : "text-foreground"
                        )}>
                            {conflictPct}%
                        </span>
                    </div>
                    <div className="text-xs text-muted-foreground mt-3 flex items-center gap-1">
                        {conflictPct > 30 ? <AlertTriangle className="w-3 h-3 text-destructive" /> : <CheckCircle2 className="w-3 h-3 text-success" />}
                        {conflictPct > 30 ? 'High conflicting signals' : 'Signals mostly align'}
                    </div>
                </Card>
            </div>

            {/* Hypotheses */}
            <Card className="p-4 flex-1">
                <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <BrainCircuit className="w-4 h-4 text-primary" />
                    Generated Hypotheses
                </h3>
                <div className="space-y-3">
                    {hypotheses.map((hyp: any, i: number) => (
                        <div key={i} className="p-3 rounded-lg border border-border bg-card hover:bg-muted/30 transition-colors">
                            <div className="flex items-start justify-between mb-1">
                                <span className="font-medium text-sm">Hypothesis {i + 1}</span>
                                <Badge variant={hyp.confidence > 0.7 ? "default" : "secondary"}>
                                    {Math.round(hyp.confidence * 100)}% Conf
                                </Badge>
                            </div>
                            <p className="text-sm text-muted-foreground mb-2">{hyp.description || hyp.reasoning}</p>
                            <div className="text-xs text-muted-foreground bg-muted/50 p-2 rounded">
                                <span className="font-semibold">Reasoning: </span>
                                {hyp.reasoning}
                            </div>
                        </div>
                    ))}
                </div>
            </Card>

            {/* Evidence Gaps & Actions */}
            <Card className="p-4">
                <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <HelpCircle className="w-4 h-4 text-orange-500" />
                    Evidence Gaps & Actions
                </h3>

                {missing_evidence.length > 0 ? (
                    <div className="space-y-3">
                        {missing_evidence.map((gap: any, i: number) => (
                            <div key={i} className="flex items-start gap-3 p-2 text-sm bg-orange-500/5 border border-orange-500/20 rounded">
                                <AlertTriangle className="w-4 h-4 text-orange-500 flex-shrink-0 mt-0.5" />
                                <div className="flex-1">
                                    <div className="font-medium text-foreground">{gap.description}</div>
                                    <div className="text-xs text-muted-foreground">Impact: {gap.impact}</div>
                                </div>
                                <Button size="sm" className="h-6 text-xs px-2" variant="outline" onClick={() => onRequestEvidence([gap.evidence_type || 'unknown'])}>
                                    Request
                                </Button>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="text-sm text-muted-foreground italic p-2">
                        No critical evidence gaps identified.
                    </div>
                )}

                <div className="mt-4 pt-4 border-t border-border flex justify-end gap-2">
                    <Button variant="outline" size="sm">Freeze Flow</Button>
                    <Button size="sm">Convert to Incident <ArrowRight className="w-4 h-4 ml-2" /></Button>
                </div>
            </Card>
        </div>
    )
}
