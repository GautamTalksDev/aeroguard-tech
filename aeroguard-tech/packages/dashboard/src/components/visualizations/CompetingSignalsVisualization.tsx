import { useEffect, useRef } from 'react'
import * as d3 from 'd3'

interface Signal {
  signal_id: string
  signal_type: string
  strength: number
  direction: string
  conflicts_with?: string[]
}

interface Decision {
  id: string
  title: string
}

interface CompetingSignalsVisualizationProps {
  signals: Signal[]
  decisions: Decision[]
}

function CompetingSignalsVisualization({ signals, decisions }: CompetingSignalsVisualizationProps) {
  const svgRef = useRef<SVGSVGElement>(null)

  useEffect(() => {
    if (!svgRef.current || signals.length === 0) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const width = 600
    const height = 500
    const margin = { top: 40, right: 40, bottom: 60, left: 80 }

    svg.attr('width', width).attr('height', height)

    const g = svg.append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`)

    const chartWidth = width - margin.left - margin.right
    const chartHeight = height - margin.top - margin.bottom

    // Prepare nodes with positions
    const nodes = signals.map(s => ({ ...s, x: 0, y: 0 }))
    
    // Create force simulation
    const simulation = d3.forceSimulation(nodes as any)
      .force('link', d3.forceLink().id((d: any) => d.signal_id).distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(chartWidth / 2, chartHeight / 2))
      .force('collision', d3.forceCollide().radius(30))

    // Create links for conflicts
    const links: any[] = []
    signals.forEach(signal => {
      if (signal.conflicts_with) {
        signal.conflicts_with.forEach(conflictId => {
          const target = signals.find(s => s.signal_id === conflictId)
          if (target) {
            links.push({ source: signal.signal_id, target: conflictId })
          }
        })
      }
    })

    simulation.force('link')?.links(links)

    // Color scale for direction
    const colorScale = d3.scaleOrdinal()
      .domain(['positive', 'negative', 'neutral'])
      .range(['#4CAF50', '#f44336', '#9E9E9E'])

    // Draw links
    const link = g.append('g')
      .selectAll('line')
      .data(links)
      .enter()
      .append('line')
      .attr('stroke', '#999')
      .attr('stroke-opacity', 0.6)
      .attr('stroke-width', 2)
      .attr('stroke-dasharray', '5,5')

    // Draw nodes (signals)
    const node = g.append('g')
      .selectAll('circle')
      .data(nodes)
      .enter()
      .append('circle')
      .attr('r', d => 15 + d.strength * 20)
      .attr('fill', d => colorScale(d.direction) as string)
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .call(drag(simulation))

    // Labels
    const label = g.append('g')
      .selectAll('text')
      .data(nodes)
      .enter()
      .append('text')
      .text(d => d.signal_id)
      .style('font-size', '10px')
      .style('text-anchor', 'middle')
      .style('pointer-events', 'none')

    // Tooltip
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

    node
      .on('mouseover', (event, d) => {
        tooltip.transition().duration(200).style('opacity', 1)
        tooltip.html(`
          <strong>${d.signal_id}</strong><br/>
          Type: ${d.signal_type}<br/>
          Strength: ${(d.strength * 100).toFixed(1)}%<br/>
          Direction: ${d.direction}<br/>
          Conflicts: ${d.conflicts_with?.length || 0}
        `)
          .style('left', (event.pageX + 10) + 'px')
          .style('top', (event.pageY - 10) + 'px')
      })
      .on('mouseout', () => {
        tooltip.transition().duration(200).style('opacity', 0)
      })

    // Update positions on simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => d.source.x)
        .attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x)
        .attr('y2', (d: any) => d.target.y)

      node
        .attr('cx', (d: any) => d.x)
        .attr('cy', (d: any) => d.y)

      label
        .attr('x', (d: any) => d.x)
        .attr('y', (d: any) => d.y + 25)
    })

    // Title
    svg.append('text')
      .attr('x', width / 2)
      .attr('y', 20)
      .style('text-anchor', 'middle')
      .style('font-size', '16px')
      .style('font-weight', 'bold')
      .text('Competing Signals Network')

    // Legend
    const legend = svg.append('g')
      .attr('transform', `translate(${width - 150}, ${height - 120})`)

    const legendData = [
      { color: '#4CAF50', label: 'Positive' },
      { color: '#f44336', label: 'Negative' },
      { color: '#9E9E9E', label: 'Neutral' }
    ]

    legendData.forEach((item, i) => {
      const legendItem = legend.append('g')
        .attr('transform', `translate(0, ${i * 20})`)
      
      legendItem.append('circle')
        .attr('r', 8)
        .attr('fill', item.color)
      
      legendItem.append('text')
        .attr('x', 15)
        .attr('y', 5)
        .style('font-size', '12px')
        .text(item.label)
    })

    // Drag handler
    function drag(simulation: d3.Simulation<any, any>) {
      return d3.drag()
        .on('start', (event, d: any) => {
          if (!event.active) simulation.alphaTarget(0.3).restart()
          d.fx = d.x
          d.fy = d.y
        })
        .on('drag', (event, d: any) => {
          d.fx = event.x
          d.fy = event.y
        })
        .on('end', (event, d: any) => {
          if (!event.active) simulation.alphaTarget(0)
          d.fx = null
          d.fy = null
        })
    }

  }, [signals, decisions])

  return <svg ref={svgRef}></svg>
}

export default CompetingSignalsVisualization

