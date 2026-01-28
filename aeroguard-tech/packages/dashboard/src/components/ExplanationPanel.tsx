import React from 'react'

interface ExplanationPanelProps {
  explanation: any
}

function ExplanationPanel({ explanation }: ExplanationPanelProps) {
  if (!explanation) {
    return <div>No explanation available</div>
  }

  return (
    <div className="explanation-panel">
      <h3>Ranking Rationale</h3>
      <p>{explanation.summary || explanation.ranking_rationale || 'No summary available'}</p>

      {explanation.ranking_details && explanation.ranking_details.length > 0 && (
        <>
          <h3>Decision Details</h3>
          {explanation.ranking_details.map((detail: any, idx: number) => (
            <div key={idx} style={{ marginBottom: '1rem', padding: '0.5rem', background: '#fff', borderRadius: '4px' }}>
              <strong>{detail.title || detail.decision_id}</strong>
              <p><em>Why ranked here:</em> {detail.why_ranked_here || detail.reasoning}</p>
              <p>Priority: {detail.priority_score} | Confidence: {(detail.confidence * 100).toFixed(1)}% | Uncertainty: {(detail.uncertainty * 100).toFixed(1)}%</p>
              {detail.conflicting_signals && detail.conflicting_signals.length > 0 && (
                <p><strong>Conflicts:</strong> {detail.conflicting_signals.join(', ')}</p>
              )}
              {detail.uncertainty_reasons && detail.uncertainty_reasons.length > 0 && (
                <p><strong>Missing Evidence:</strong> {detail.uncertainty_reasons.join(', ')}</p>
              )}
            </div>
          ))}
        </>
      )}

      {explanation.conflicts && (
        <>
          <h3>Key Conflicts</h3>
          <ul>
            {explanation.conflicts.key_conflicts?.map((conflict: string, idx: number) => (
              <li key={idx}>{conflict}</li>
            ))}
          </ul>
          {explanation.conflicts.conflict_details && explanation.conflicts.conflict_details.length > 0 && (
            <div>
              <h4>Conflict Details</h4>
              {explanation.conflicts.conflict_details.map((conflict: any, idx: number) => (
                <div key={idx} style={{ marginBottom: '0.5rem', padding: '0.5rem', background: '#fff', borderRadius: '4px' }}>
                  <strong>{conflict.signal_id}</strong>: {conflict.reason}
                  {conflict.resolution_suggestion && (
                    <p><em>Suggestion:</em> {conflict.resolution_suggestion}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {explanation.evidence_gaps && (
        <>
          <h3>Evidence Gaps</h3>
          <ul>
            {explanation.evidence_gaps.missing_evidence?.map((gap: string, idx: number) => (
              <li key={idx}>{gap}</li>
            ))}
          </ul>
          {explanation.evidence_gaps.impact_assessment && (
            <div>
              <h4>Impact Assessment</h4>
              <p>Total gaps: {explanation.evidence_gaps.impact_assessment.total_gaps}</p>
              {explanation.evidence_gaps.impact_assessment.high_impact && explanation.evidence_gaps.impact_assessment.high_impact.length > 0 && (
                <div>
                  <strong>High Impact:</strong>
                  {explanation.evidence_gaps.impact_assessment.high_impact.map((item: any, idx: number) => (
                    <div key={idx} style={{ marginLeft: '1rem', marginTop: '0.5rem' }}>
                      {item.decision_id}: {item.estimated_improvement}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </>
      )}

      {explanation.recommendations && explanation.recommendations.length > 0 && (
        <>
          <h3>Recommendations</h3>
          <ul>
            {explanation.recommendations.map((rec: string, idx: number) => (
              <li key={idx}>{rec}</li>
            ))}
          </ul>
        </>
      )}

      {explanation.confidence_breakdown && (
        <>
          <h3>Confidence Breakdown</h3>
          <ul>
            {Object.entries(explanation.confidence_breakdown).map(([key, value]: [string, any]) => (
              <li key={key}>
                <strong>{key}:</strong> {(value * 100).toFixed(1)}%
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  )
}


export default ExplanationPanel

