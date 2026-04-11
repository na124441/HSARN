/* renderer.js - runs in the BrowserWindow (renderer process) */
import * as d3 from 'https://cdn.jsdelivr.net/npm/d3@7/+esm';

// -------------------------------------------------------------
// Load BN definition (topology + CPT) from the bundled JSON files
// -------------------------------------------------------------
async function loadNetwork() {
  const netDef = await fetch('bn/network.json').then(r => r.json());
  return { netDef };
}

// -----------------------------------------------------------------
// Draw the DAG with D3
// -----------------------------------------------------------------
function drawGraph(netDef) {
  const container = document.getElementById('graph-container');
  const width = container.clientWidth;
  const height = container.clientHeight;

  const svg = d3.select('#graph')
    .attr('viewBox', [0, 0, width, height]);

  const simulation = d3.forceSimulation(netDef.nodes)
    .force('link', d3.forceLink(netDef.links).id(d => d.id).distance(120)) // Reduced distance
    .force('charge', d3.forceManyBody().strength(-400)) // Reduced repulsion to keep it tighter
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collide', d3.forceCollide().radius(40)); // Reduced collision radius

  // Build the arrow.
  svg.append("svg:defs").selectAll("marker")
    .data(["end"])
    .enter().append("svg:marker")
    .attr("id", String)
    .attr("viewBox", "0 -5 10 10")
    .attr("refX", 25) // Adjusted for smaller nodes
    .attr("refY", 0)
    .attr("markerWidth", 6)
    .attr("markerHeight", 6)
    .attr("orient", "auto")
    .append("svg:path")
    .attr("d", "M0,-5L10,0L0,5")
    .attr("fill", "rgba(0, 210, 255, 0.5)");

  const link = svg.append('g')
    .attr('stroke', 'rgba(0, 210, 255, 0.3)')
    .attr('stroke-width', 2) // Thinner links
    .selectAll('line')
    .data(netDef.links)
    .join('line')
    .attr("marker-end", "url(#end)");

  const node = svg.append('g')
    .selectAll('g')
    .data(netDef.nodes)
    .join('g')
    .call(d3.drag()
      .on("start", dragstarted)
      .on("drag", dragged)
      .on("end", dragended));

  node.append('circle')
    .attr('r', 18) // Smaller nodes
    .attr('fill', 'rgba(10, 15, 25, 0.9)')
    .attr('stroke', '#00D2FF')
    .attr('stroke-width', 1.5)
    .style('filter', 'drop-shadow(0 0 8px rgba(0, 210, 255, 0.3))');

  node.append('text')
    .attr('text-anchor', 'middle')
    .attr('dy', 30) // Adjusted text position
    .style('font-family', "'JetBrains Mono', monospace")
    .style('font-size', '10px') // Smaller text
    .style('fill', '#E2E8F0')
    .text(d => d.label);

  simulation.on('tick', () => {
    link
      .attr('x1', d => d.source.x)
      .attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x)
      .attr('y2', d => d.target.y);

    node.attr('transform', d => `translate(${d.x},${d.y})`);
  });

  // Re-enable drag functionality
  function dragstarted(event, d) {
    if (!event.active) simulation.alphaTarget(0.3).restart();
    d.fx = d.x;
    d.fy = d.y;
  }

  function dragged(event, d) {
    d.fx = event.x;
    d.fy = event.y;
  }

  function dragended(event, d) {
    if (!event.active) simulation.alphaTarget(0);
    d.fx = null;
    d.fy = null;
  }
}

// -----------------------------------------------------------------
// UI wiring
// -----------------------------------------------------------------
document.addEventListener('DOMContentLoaded', async () => {
  // 1. draw static graph
  const { netDef } = await loadNetwork();
  drawGraph(netDef);

  // Handle window resize for graph
  window.addEventListener('resize', () => {
    d3.select('#graph').selectAll('*').remove();
    drawGraph(netDef);
  });

  // 2. wire sliders -> compute button
  const btn = document.getElementById('computeBtn');
  btn.addEventListener('click', async () => {
    // read slider values (range 0-1)
    const evidence = {
      B_intact:   +document.getElementById('s_intact').value,
      B_flood:    +document.getElementById('s_flood').value,
      B_seismic:  +document.getElementById('s_seismic').value
    };

    // show "working" spinner
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Computing...';

    const explanationEl = document.getElementById('explanation');

    try {
        const result = await window.api.computeRisk(evidence);

        // 3. display results
        const riskPercentage = (result.risk * 100).toFixed(1);
        const riskEl = document.getElementById('riskValue');

        riskEl.textContent = riskPercentage + ' %';

        // Dynamic coloring based on risk level
        riskEl.className = 'risk-value'; // Reset classes
        if (result.risk > 0.6) {
          riskEl.classList.add('high');
        } else if (result.risk > 0.3) {
          riskEl.classList.add('medium');
        } else {
          riskEl.classList.add('low');
        }

        // Append new logs instead of replacing, and scroll to bottom
        const timestamp = new Date().toLocaleTimeString('en-US', {hour12:false});
        explanationEl.textContent += `\n\n[${timestamp}] Evaluation Complete:\n${result.explanation}`;
        explanationEl.scrollTop = explanationEl.scrollHeight;

    } catch (e) {
        console.error("Error computing risk:", e);
        const timestamp = new Date().toLocaleTimeString('en-US', {hour12:false});
        explanationEl.textContent += `\n\n[${timestamp}] [ERROR] Calculation failed. Check system logs.`;
        explanationEl.scrollTop = explanationEl.scrollHeight;
    }

    btn.disabled = false;
    btn.innerHTML = '<i class="fa-solid fa-bolt"></i> Compute Risk';
  });
});