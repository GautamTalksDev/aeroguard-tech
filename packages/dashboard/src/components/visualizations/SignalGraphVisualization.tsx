import React, { useEffect, useRef, useState } from 'react'
import * as d3 from 'd3'

interface Signal {
  signal_id: string
  signal_type: string
  value: number
  confidence?: number
  severity_hint?: number
  source_trust?: number
  source?: string
  timestamp?: string
  metadata?: any
}

interface SignalGraphProps {
  signals: Signal[]
  incidents?: any[]
  entities?: any[]
}

interface GraphNode extends Signal {
  id: string
  group: 'supportive' | 'conflicting'
  x?: number
  y?: number
  vx?: number
  vy?: number
}

interface GraphLink {
  source: string | GraphNode
  target: string | GraphNode
  type: 'incident' | 'entity'
  incident_id?: string
  entity_id?: string
}

function SignalGraphVisualization({ signals, incidents = [], entities = [] }: SignalGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null)
  const [hoveredNode, setHoveredNode] = useState<GraphNode | null>(null)
  const [hoveredLink, setHoveredLink] = useState<GraphLink | null>(null)

  useEffect(() => {
    if (!signals || signals.length === 0 || !svgRef.current) return

    // Clear previous render
    d3.select(svgRef.current).selectAll('*').remove()

    const width = 800
    const height = 600
    const margin = { top: 20, right: 20, bottom: 80, left: 20 }

    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height)

    const g = svg.append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`)

    const chartWidth = width - margin.left - margin.right
    const chartHeight = height - margin.top - margin.bottom

    // Categorize signals as supportive or conflicting
    const nodes: GraphNode[] = signals.map(signal => {
      const value = signal.value || 0
      const group: 'supportive' | 'conflicting' = value >= 0 ? 'supportive' : 'conflicting'
      
      return {
        ...signal,
        id: signal.signal_id,
        group,
        confidence: signal.confidence ?? 0.7,
        severity_hint: signal.severity_hint ?? Math.abs(value),
        source_trust: signal.source_trust ?? 0.5
      }
    })

    // Create links based on shared incidents or entities
    const links: GraphLink[] = []
    
    // Group signals by incident (if metadata contains incident_id)
    const signalsByIncident = new Map<string, string[]>()
    signals.forEach(signal => {
      const incidentId = signal.metadata?.incident_id
      if (incidentId) {
        if (!signalsByIncident.has(incidentId)) {
          signalsByIncident.set(incidentId, [])
        }
        signalsByIncident.get(incidentId)!.push(signal.signal_id)
      }
    })

    // Create links for signals sharing the same incident
    signalsByIncident.forEach((signalIds, incidentId) => {
      for (let i = 0; i < signalIds.length; i++) {
        for (let j = i + 1; j < signalIds.length; j++) {
          links.push({
            source: signalIds[i],
            target: signalIds[j],
            type: 'incident',
            incident_id: incidentId
          })
        }
      }
    })

    // Group signals by entity (if metadata contains entity_id)
    const signalsByEntity = new Map<string, string[]>()
    signals.forEach(signal => {
      const entityId = signal.metadata?.entity_id
      if (entityId) {
        if (!signalsByEntity.has(entityId)) {
          signalsByEntity.set(entityId, [])
        }
        signalsByEntity.get(entityId)!.push(signal.signal_id)
      }
    })

    // Create links for signals sharing the same entity
    signalsByEntity.forEach((signalIds, entityId) => {
      for (let i = 0; i < signalIds.length; i++) {
        for (let j = i + 1; j < signalIds.length; j++) {
          links.push({
            source: signalIds[i],
            target: signalIds[j],
            type: 'entity',
            entity_id: entityId
          })
        }
      }
    })

    // If no links from metadata, create some demo links
    if (links.length === 0 && nodes.length > 1) {
      // Connect first few signals as demo
      for (let i = 0; i < Math.min(3, nodes.length - 1); i++) {
        links.push({
          source: nodes[i].id,
          target: nodes[i + 1].id,
          type: 'incident',
          incident_id: 'demo_incident'
        })
      }
    }

    // Create force simulation
    const simulation = d3.forceSimulation(nodes as any)
      .force('link', d3.forceLink(links).id((d: any) => d.id).distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(chartWidth / 2, chartHeight / 2))
      .force('collision', d3.forceCollide().radius((d: any) => {
        const node = d as GraphNode
        return Math.max(10, (node.severity_hint || 0.5) * 30) + 5
      }))
      .force('x', d3.forceX(chartWidth / 2).strength(0.1))
      .force('y', d3.forceY(chartHeight / 2).strength(0.1))

    // Add grouping force to separate supportive and conflicting
    simulation.force('group', d3.forceY((d: any) => {
      const node = d as GraphNode
      return node.group === 'supportive' ? chartHeight * 0.3 : chartHeight * 0.7
    }).strength(0.3))

    // Create links
    const link = g.append('g')
      .attr('class', 'links')
      .selectAll('line')
      .data(links)
      .enter()
      .append('line')
      .attr('stroke', (d: GraphLink) => d.type === 'incident' ? '#4CAF50' : '#2196F3')
      .attr('stroke-width', 2)
      .attr('stroke-opacity', 0.3)
      .on('mouseover', function(event, d) {
        setHoveredLink(d)
        d3.select(this).attr('stroke-opacity', 0.8).attr('stroke-width', 3)
      })
      .on('mouseout', function() {
        setHoveredLink(null)
        d3.select(this).attr('stroke-opacity', 0.3).attr('stroke-width', 2)
      })

    // Create nodes
    const node = g.append('g')
      .attr('class', 'nodes')
      .selectAll('circle')
      .data(nodes)
      .enter()
      .append('circle')
      .attr('r', (d: GraphNode) => Math.max(8, (d.severity_hint || 0.5) * 25))
      .attr('fill', (d: GraphNode) => d.group === 'supportive' ? '#4CAF50' : '#f44336')
      .attr('fill-opacity', (d: GraphNode) => d.confidence || 0.7)
      .attr('stroke', (d: GraphNode) => {
        const trust = d.source_trust || 0.5
        if (trust >= 0.8) return '#FFD700' // Gold for high trust
        if (trust >= 0.5) return '#FFA500' // Orange for medium trust
        return '#888' // Gray for low trust
      })
      .attr('stroke-width', (d: GraphNode) => {
        const trust = d.source_trust || 0.5
        return Math.max(1, trust * 4)
      })
      .style('cursor', 'pointer')
      .on('mouseover', function(event, d) {
        setHoveredNode(d)
        d3.select(this)
          .attr('stroke-width', (d: GraphNode) => Math.max(3, ((d.source_trust || 0.5) * 4) + 2))
          .raise()
      })
      .on('mouseout', function(event, d) {
        setHoveredNode(null)
        d3.select(this)
          .attr('stroke-width', (d: GraphNode) => Math.max(1, (d.source_trust || 0.5) * 4))
      })

    // Add labels
    const labels = g.append('g')
      .attr('class', 'labels')
      .selectAll('text')
      .data(nodes)
      .enter()
      .append('text')
      .text((d: GraphNode) => d.signal_id.substring(0, 8))
      .attr('font-size', '10px')
      .attr('fill', '#333')
      .attr('text-anchor', 'middle')
      .attr('dy', (d: GraphNode) => Math.max(12, (d.severity_hint || 0.5) * 25) + 5)

    // Update positions on simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => (d.source as GraphNode).x || 0)
        .attr('y1', (d: any) => (d.source as GraphNode).y || 0)
        .attr('x2', (d: any) => (d.target as GraphNode).x || 0)
        .attr('y2', (d: any) => (d.target as GraphNode).y || 0)

      node
        .attr('cx', (d: GraphNode) => d.x || 0)
        .attr('cy', (d: GraphNode) => d.y || 0)

      labels
        .attr('x', (d: GraphNode) => d.x || 0)
        .attr('y', (d: GraphNode) => d.y || 0)
    })

    // Cleanup
    return () => {
      simulation.stop()
    }
  }, [signals, incidents, entities])

  return (
    <div style={{ position: 'relative', width: '100%' }}>
      <svg ref={svgRef} style={{ display: 'block', margin: '0 auto' }} />
      
      {/* Legend */}
      <div style={{
        position: 'absolute',
        top: 10,
        right: 10,
        background: 'white',
        padding: '12px',
        borderRadius: '8px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        fontSize: '12px',
        zIndex: 10
      }}>
        <div style={{ marginBottom: '8px', fontWeight: 'bold' }}>Legend</div>
        
        <div style={{ marginBottom: '6px' }}>
          <strong>Nodes:</strong>
        </div>
        <div style={{ marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
          <div style={{
            width: '12px',
            height: '12px',
            borderRadius: '50%',
            background: '#4CAF50',
            marginRight: '6px',
            opacity: 0.7
          }} />
          <span>Supportive (opacity = confidence)</span>
        </div>
        <div style={{ marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
          <div style={{
            width: '12px',
            height: '12px',
            borderRadius: '50%',
            background: '#f44336',
            marginRight: '6px',
            opacity: 0.7
          }} />
          <span>Conflicting (opacity = confidence)</span>
        </div>
        <div style={{ marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
          <div style={{
            width: '12px',
            height: '12px',
            borderRadius: '50%',
            border: '2px solid #FFD700',
            marginRight: '6px'
          }} />
          <span>Size = severity, Border = trust</span>
        </div>
        
        <div style={{ marginTop: '8px', marginBottom: '6px' }}>
          <strong>Edges:</strong>
        </div>
        <div style={{ marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
          <div style={{
            width: '20px',
            height: '2px',
            background: '#4CAF50',
            marginRight: '6px',
            opacity: 0.3
          }} />
          <span>Shared Incident</span>
        </div>
        <div style={{ marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
          <div style={{
            width: '20px',
            height: '2px',
            background: '#2196F3',
            marginRight: '6px',
            opacity: 0.3
          }} />
          <span>Shared Entity</span>
        </div>
      </div>

      {/* Hover Tooltip */}
      {(hoveredNode || hoveredLink) && (
        <div style={{
          position: 'absolute',
          bottom: 10,
          left: 10,
          background: 'rgba(0, 0, 0, 0.8)',
          color: 'white',
          padding: '12px',
          borderRadius: '8px',
          fontSize: '12px',
          maxWidth: '300px',
          zIndex: 10
        }}>
          {hoveredNode && (
            <div>
              <div style={{ fontWeight: 'bold', marginBottom: '6px' }}>
                Signal: {hoveredNode.signal_id}
              </div>
              <div>Type: {hoveredNode.signal_type}</div>
              <div>Value: {hoveredNode.value?.toFixed(2)}</div>
              <div>Group: {hoveredNode.group}</div>
              <div>Confidence: {(hoveredNode.confidence || 0).toFixed(2)}</div>
              <div>Severity: {(hoveredNode.severity_hint || 0).toFixed(2)}</div>
              <div>Source Trust: {(hoveredNode.source_trust || 0).toFixed(2)}</div>
              {hoveredNode.source && <div>Source: {hoveredNode.source}</div>}
            </div>
          )}
          {hoveredLink && (
            <div>
              <div style={{ fontWeight: 'bold', marginBottom: '6px' }}>
                Connection: {hoveredLink.type === 'incident' ? 'Shared Incident' : 'Shared Entity'}
              </div>
              {hoveredLink.incident_id && <div>Incident: {hoveredLink.incident_id}</div>}
              {hoveredLink.entity_id && <div>Entity: {hoveredLink.entity_id}</div>}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default SignalGraphVisualization

