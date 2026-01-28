import { useEffect, useRef, useState } from 'react'
import * as d3 from 'd3'

interface WhatIfVisualizationProps {
  baseResult: any
  whatIfResult: any
  onWhatIf: (scenario: any) => void
}

function WhatIfVisualization({ baseResult, whatIfResult, onWhatIf }: WhatIfVisualizationProps) {
  const svgRef = useRef<SVGSVGElement>(null)
  const [scenarioInput, setScenarioInput] = useState('')

  useEffect(() => {
    if (!svgRef.current || !baseResult) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const width = 800
    const height = 400
    const margin = { top: 40, right: 40, bottom: 60, left: 100 }

    svg.attr('width', width).attr('height', height)

    const baseDecisions = baseResult.analysis?.ranked_decisions || []
    const scenarioDecisions = whatIfResult?.scenario_analysis?.ranked_decisions || baseDecisions

    // Create comparison chart
    const g = svg.append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`)

    const chartWidth = width - margin.left - margin.right
    const chartHeight = height - margin.top - margin.bottom

    // Scales
    const xScale = d3.scaleBand()
      .domain(baseDecisions.map((d: any) => d.id))
      .range([0, chartWidth])
      .padding(0.2)

    const yScale = d3.scaleLinear()
      .domain([0, 100])
      .range([chartHeight, 0])

    // Base priorities (left side of grouped bar)
    const baseBars = g.selectAll('.base-bar')
      .data(baseDecisions)
      .enter()
      .append('rect')
      .attr('class', 'base-bar')
      .attr('x', (d: any) => xScale(d.id)!)
      .attr('y', (d: any) => yScale(d.priority_score))
      .attr('width', xScale.bandwidth() / 2 - 2)
      .attr('height', (d: any) => chartHeight - yScale(d.priority_score))
      .attr('fill', '#667eea')
      .attr('opacity', 0.7)

    // Scenario priorities (right side of grouped bar)
    const scenarioBars = g.selectAll('.scenario-bar')
      .data(scenarioDecisions)
      .enter()
      .append('rect')
      .attr('class', 'scenario-bar')
      .attr('x', (d: any) => (xScale(d.id)! + xScale.bandwidth() / 2 + 2))
      .attr('y', (d: any) => {
        const decision = scenarioDecisions.find((sd: any) => sd.id === d.id)
        return yScale(decision?.priority_score || d.priority_score)
      })
      .attr('width', xScale.bandwidth() / 2 - 2)
      .attr('height', (d: any) => {
        const decision = scenarioDecisions.find((sd: any) => sd.id === d.id)
        const score = decision?.priority_score || d.priority_score
        return chartHeight - yScale(score)
      })
      .attr('fill', '#f44336')
      .attr('opacity', 0.7)

    // Change arrows
    baseDecisions.forEach((baseDecision: any) => {
      const scenarioDecision = scenarioDecisions.find((sd: any) => sd.id === baseDecision.id)
      if (scenarioDecision && Math.abs(scenarioDecision.priority_score - baseDecision.priority_score) > 1) {
        const x = xScale(baseDecision.id)! + xScale.bandwidth() / 2
        const baseY = yScale(baseDecision.priority_score)
        const scenarioY = yScale(scenarioDecision.priority_score)
        const change = scenarioDecision.priority_score - baseDecision.priority_score

        // Arrow
        const arrow = g.append('g')
          .attr('transform', `translate(${x}, ${(baseY + scenarioY) / 2})`)

        arrow.append('line')
          .attr('x1', 0)
          .attr('x2', change > 0 ? 30 : -30)
          .attr('y1', 0)
          .attr('y2', 0)
          .attr('stroke', change > 0 ? '#4CAF50' : '#f44336')
          .attr('stroke-width', 2)
          .attr('marker-end', `url(#arrowhead-${change > 0 ? 'up' : 'down'})`)

        // Arrowhead markers
        if (!svg.select('#arrowhead-up').node()) {
          svg.append('defs').append('marker')
            .attr('id', 'arrowhead-up')
            .attr('viewBox', '0 0 10 10')
            .attr('refX', 8)
            .attr('refY', 5)
            .attr('markerWidth', 6)
            .attr('markerHeight', 6)
            .attr('orient', 'auto')
            .append('path')
            .attr('d', 'M 0 0 L 10 5 L 0 10 z')
            .attr('fill', '#4CAF50')

          svg.select('defs').append('marker')
            .attr('id', 'arrowhead-down')
            .attr('viewBox', '0 0 10 10')
            .attr('refX', 2)
            .attr('refY', 5)
            .attr('markerWidth', 6)
            .attr('markerHeight', 6)
            .attr('orient', 'auto')
            .append('path')
            .attr('d', 'M 10 0 L 0 5 L 10 10 z')
            .attr('fill', '#f44336')
        }
      }
    })

    // X axis
    g.append('g')
      .attr('transform', `translate(0,${chartHeight})`)
      .call(d3.axisBottom(xScale))
      .selectAll('text')
      .attr('transform', 'rotate(-45)')
      .style('text-anchor', 'end')
      .style('font-size', '10px')

    // Y axis
    g.append('g')
      .call(d3.axisLeft(yScale))

    // Labels
    g.append('text')
      .attr('transform', 'rotate(-90)')
      .attr('y', -60)
      .attr('x', -chartHeight / 2)
      .style('text-anchor', 'middle')
      .style('font-size', '14px')
      .text('Priority Score')

    // Title
    svg.append('text')
      .attr('x', width / 2)
      .attr('y', 20)
      .style('text-anchor', 'middle')
      .style('font-size', '16px')
      .style('font-weight', 'bold')
      .text('What-If Reprioritization Comparison')

    // Legend
    const legend = svg.append('g')
      .attr('transform', `translate(${width - 200}, ${height - 80})`)

    legend.append('rect')
      .attr('width', 15)
      .attr('height', 15)
      .attr('fill', '#667eea')
      .attr('opacity', 0.7)
    legend.append('text')
      .attr('x', 20)
      .attr('y', 12)
      .style('font-size', '12px')
      .text('Base Priority')

    legend.append('rect')
      .attr('y', 20)
      .attr('width', 15)
      .attr('height', 15)
      .attr('fill', '#f44336')
      .attr('opacity', 0.7)
    legend.append('text')
      .attr('x', 20)
      .attr('y', 32)
      .style('font-size', '12px')
      .text('Scenario Priority')

  }, [baseResult, whatIfResult])

  const handleWhatIf = () => {
    try {
      const scenario = JSON.parse(scenarioInput || '{}')
      onWhatIf({
        description: scenario.description || 'Custom scenario',
        signal_modifications: scenario.signal_modifications || [],
        new_signals: scenario.new_signals || []
      })
    } catch (e) {
      alert('Invalid JSON for scenario')
    }
  }

  return (
    <div>
      <div style={{ marginBottom: '1rem' }}>
        <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
          Scenario Changes (JSON):
        </label>
        <textarea
          value={scenarioInput}
          onChange={(e) => setScenarioInput(e.target.value)}
          placeholder='{"description": "Increase market signal", "signal_modifications": [{"signal_id": "s1", "updates": {"value": 0.9}}]}'
          rows={3}
          style={{ width: '100%', padding: '0.5rem', border: '2px solid #ddd', borderRadius: '4px' }}
        />
        <button onClick={handleWhatIf} style={{ marginTop: '0.5rem' }}>
          Run What-If Analysis
        </button>
      </div>
      <svg ref={svgRef}></svg>
      {whatIfResult?.whatif_explanation && (
        <div style={{ marginTop: '1rem', padding: '1rem', background: '#f8f9fa', borderRadius: '4px' }}>
          <h4>Scenario Impact:</h4>
          <p>{whatIfResult.whatif_explanation.impact_summary?.decisions_affected || 0} decisions affected</p>
          {whatIfResult.whatif_explanation.ranking_changes && (
            <ul>
              {whatIfResult.whatif_explanation.ranking_changes.map((change: any, idx: number) => (
                <li key={idx}>
                  {change.decision_id}: Rank {change.old_rank} → {change.new_rank} 
                  ({change.priority_change > 0 ? '+' : ''}{change.priority_change.toFixed(1)} priority)
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  )
}

export default WhatIfVisualization

