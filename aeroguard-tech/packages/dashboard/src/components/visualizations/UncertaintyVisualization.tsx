import { useEffect, useRef } from 'react'
import * as d3 from 'd3'

interface Decision {
  id: string
  title: string
  priority_score: number
  confidence: number
  uncertainty: number
}

interface UncertaintyVisualizationProps {
  decisions: Decision[]
}

function UncertaintyVisualization({ decisions }: UncertaintyVisualizationProps) {
  const svgRef = useRef<SVGSVGElement>(null)

  useEffect(() => {
    if (!svgRef.current || decisions.length === 0) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const width = 600
    const height = 400
    const margin = { top: 40, right: 40, bottom: 60, left: 80 }

    svg.attr('width', width).attr('height', height)

    const g = svg.append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`)

    const chartWidth = width - margin.left - margin.right
    const chartHeight = height - margin.top - margin.bottom

    // Scales
    const xScale = d3.scaleBand()
      .domain(decisions.map(d => d.id))
      .range([0, chartWidth])
      .padding(0.2)

    const yScale = d3.scaleLinear()
      .domain([0, 1])
      .range([chartHeight, 0])

    const colorScale = d3.scaleSequential(d3.interpolateRdYlGn)
      .domain([1, 0]) // High uncertainty = red, low = green

    // Uncertainty bars
    const uncertaintyBars = g.selectAll('.uncertainty-bar')
      .data(decisions)
      .enter()
      .append('rect')
      .attr('class', 'uncertainty-bar')
      .attr('x', d => xScale(d.id)!)
      .attr('y', d => yScale(d.uncertainty))
      .attr('width', xScale.bandwidth())
      .attr('height', d => chartHeight - yScale(d.uncertainty))
      .attr('fill', d => colorScale(d.uncertainty))
      .attr('opacity', 0.7)

    // Confidence overlay (lighter)
    const confidenceBars = g.selectAll('.confidence-bar')
      .data(decisions)
      .enter()
      .append('rect')
      .attr('class', 'confidence-bar')
      .attr('x', d => xScale(d.id)!)
      .attr('y', d => yScale(d.confidence))
      .attr('width', xScale.bandwidth())
      .attr('height', d => chartHeight - yScale(d.confidence))
      .attr('fill', '#4CAF50')
      .attr('opacity', 0.3)

    // Uncertainty error bars (whiskers)
    decisions.forEach(decision => {
      const x = xScale(decision.id)! + xScale.bandwidth() / 2
      const uncertaintyY = yScale(decision.uncertainty)
      const confidenceY = yScale(decision.confidence)
      
      // Error bar line
      g.append('line')
        .attr('x1', x)
        .attr('x2', x)
        .attr('y1', uncertaintyY)
        .attr('y2', confidenceY)
        .attr('stroke', '#666')
        .attr('stroke-width', 2)
        .attr('stroke-dasharray', '3,3')

      // Top cap
      g.append('line')
        .attr('x1', x - 5)
        .attr('x2', x + 5)
        .attr('y1', uncertaintyY)
        .attr('y2', uncertaintyY)
        .attr('stroke', '#666')
        .attr('stroke-width', 2)

      // Bottom cap
      g.append('line')
        .attr('x1', x - 5)
        .attr('x2', x + 5)
        .attr('y1', confidenceY)
        .attr('y2', confidenceY)
        .attr('stroke', '#666')
        .attr('stroke-width', 2)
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
      .call(d3.axisLeft(yScale).tickFormat(d3.format('.2f')))

    // Labels
    g.append('text')
      .attr('transform', 'rotate(-90)')
      .attr('y', -50)
      .attr('x', -chartHeight / 2)
      .style('text-anchor', 'middle')
      .style('font-size', '14px')
      .text('Uncertainty / Confidence')

    g.append('text')
      .attr('transform', `translate(${chartWidth / 2}, ${chartHeight + 50})`)
      .style('text-anchor', 'middle')
      .style('font-size', '14px')
      .text('Decision')

    // Title
    svg.append('text')
      .attr('x', width / 2)
      .attr('y', 20)
      .style('text-anchor', 'middle')
      .style('font-size', '16px')
      .style('font-weight', 'bold')
      .text('Uncertainty Visualization with Confidence Overlay')

    // Legend
    const legend = svg.append('g')
      .attr('transform', `translate(${width - 150}, ${height - 100})`)

    legend.append('rect')
      .attr('width', 15)
      .attr('height', 15)
      .attr('fill', '#4CAF50')
      .attr('opacity', 0.3)
    legend.append('text')
      .attr('x', 20)
      .attr('y', 12)
      .style('font-size', '12px')
      .text('Confidence')

    legend.append('rect')
      .attr('y', 20)
      .attr('width', 15)
      .attr('height', 15)
      .attr('fill', colorScale(0.5))
      .attr('opacity', 0.7)
    legend.append('text')
      .attr('x', 20)
      .attr('y', 32)
      .style('font-size', '12px')
      .text('Uncertainty')

    // Tooltips
    const tooltip = d3.select('body').append('div')
      .attr('class', 'tooltip')
      .style('opacity', 0)
      .style('position', 'absolute')
      .style('background', 'rgba(0, 0, 0, 0.8)')
      .style('color', 'white')
      .style('padding', '8px')
      .style('border-radius', '4px')
      .style('pointer-events', 'none')
      .style('font-size', '12px')

    uncertaintyBars
      .on('mouseover', (event, d) => {
        tooltip.transition().duration(200).style('opacity', 1)
        tooltip.html(`
          <strong>${d.title}</strong><br/>
          Uncertainty: ${(d.uncertainty * 100).toFixed(1)}%<br/>
          Confidence: ${(d.confidence * 100).toFixed(1)}%<br/>
          Priority: ${d.priority_score.toFixed(1)}
        `)
          .style('left', (event.pageX + 10) + 'px')
          .style('top', (event.pageY - 10) + 'px')
      })
      .on('mouseout', () => {
        tooltip.transition().duration(200).style('opacity', 0)
      })

  }, [decisions])

  return <svg ref={svgRef}></svg>
}

export default UncertaintyVisualization

