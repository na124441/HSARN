/* -----------------------------------------------------------------
   renderer.js – Full-featured with Build and Export
   ----------------------------------------------------------------- */

document.addEventListener('DOMContentLoaded', () => {
    // --- UI Elements ---
    const buildBtn = document.getElementById('btn-build-model');
    const exportBtn = document.getElementById('btn-export-graph');
    const processLogs = document.getElementById('process-logs');
    const nodeCountEl = document.getElementById('node-count');
    const edgeCountEl = document.getElementById('edge-count');
    const inspector = document.getElementById('inspector-content');
    const graphContainer = document.getElementById('graph-container');

    // --- 3D Force-Graph Globals ---
    let Graph3D = null;
    let currentGraphData = { nodes: [], links: [] };

    // --- Logging Helper ---
    function addLog(msg) {
        const div = document.createElement('div');
        div.className = 'log-entry';
        div.innerHTML = `<span class="log-time">[${new Date().toLocaleTimeString()}]</span> ${msg.replace(/</g, "&lt;")}`;
        if (processLogs) {
            processLogs.appendChild(div);
            processLogs.scrollTop = processLogs.scrollHeight;
        }
    }

    // --- Graph Initialization ---
    function initializeGraph() {
        try {
            // Ensure WebGL component and SpriteText are fully loaded before binding
            if (typeof ForceGraph3D === 'undefined' || typeof SpriteText === 'undefined') {
                setTimeout(initializeGraph, 200);
                return;
            }

            Graph3D = ForceGraph3D()
                (graphContainer)
                .backgroundColor('#030507')
                .showNavInfo(false)
                .width(graphContainer.clientWidth)
                .height(graphContainer.clientHeight)
                .nodeThreeObject(node => {
                    const militaryColors = { 
                        building: '#4F8787', road: '#64748B', hazard: '#AE2012', sensor: '#5B8C6A'
                    };
                    const color = militaryColors[node.type] || '#2F4F4F';
                    
                    const sprite = new SpriteText(node.id);
                    sprite.color = '#E2E8F0';
                    sprite.textHeight = 3;
                    sprite.backgroundColor = 'rgba(5, 7, 10, 0.9)';
                    sprite.borderColor = color;
                    sprite.borderWidth = 0.5;
                    sprite.borderRadius = 1;
                    sprite.padding = 1.0;
                    sprite.fontFace = 'JetBrains Mono';
                    
                    // Offset slightly above the sphere
                    sprite.position.y = 8;
                    return sprite;
                })
                .nodeThreeObjectExtend(true)
                .nodeAutoColorBy('type')
                .nodeLabel(node => {
                    return `<div style="background: rgba(5,7,10,0.95); padding: 8px 12px; border: 1px solid #4F8787; border-radius: 4px; font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #E2E8F0; box-shadow: 0 4px 15px rgba(0,0,0,0.6);">
                        <strong style="color: #70B5B5; letter-spacing: 1px;">MOD: ${node.id}</strong><hr style="border: 0; border-top: 1px solid rgba(255,255,255,0.1); margin: 5px 0;">
                        <span style="color: #8591A0;">SIG_TYPE:</span> ${node.type ? node.type.toUpperCase() : 'UNKNOWN'}
                    </div>`;
                })
                .nodeColor(node => {
                    const militaryColors = { 
                        building: '#4F8787', // Tactical Teal
                        road: '#64748B',     // Slate Gray
                        hazard: '#AE2012',   // Tactical Alert
                        sensor: '#5B8C6A'    // Camo Green
                    };
                    return militaryColors[node.type] || '#2F4F4F';
                })
                .nodeRelSize(7)
                .linkDirectionalArrowLength(3.5)
                .linkDirectionalArrowRelPos(1)
                .linkColor(() => 'rgba(79, 135, 135, 0.4)')
                .linkWidth(1.2)
                .onNodeHover(node => {
                    graphContainer.style.cursor = node ? 'pointer' : null;
                    if (node) {
                        updateInspector(node);
                    } else {
                        resetInspector();
                    }
                });
            
            // Handle Container Resize
            window.addEventListener('resize', () => {
                Graph3D.width(graphContainer.clientWidth);
                Graph3D.height(graphContainer.clientHeight);
            });
            
            // Set initial empty state
            Graph3D.graphData(currentGraphData);

            addLog('3D Graph WebGL visualization ready.');
        } catch (e) {
            addLog(`❗️ Error initializing 3D Graph: ${e.message}`);
        }
    }

    // --- Update Graph with Data ---
    function updateGraph(worldGraph) {
        if (!Graph3D) return;
        try {
            const transformedData = { nodes: [], links: [] };

            // Transform Nodes
            worldGraph.Nodes.forEach(node => {
                transformedData.nodes.push({ ...node, id: node.id });
            });

            // Transform Edges
            worldGraph.Edges.forEach((edge, i) => {
                transformedData.links.push({
                    source: edge.src.id,
                    target: edge.dst.id
                });
            });

            currentGraphData = transformedData;
            Graph3D.graphData(currentGraphData);

            nodeCountEl.textContent = currentGraphData.nodes.length;
            edgeCountEl.textContent = currentGraphData.links.length;
            addLog(`✅ 3D Graph updated: ${currentGraphData.nodes.length} nodes, ${currentGraphData.links.length} edges.`);

            exportBtn.disabled = false;
            exportBtn.style.opacity = 1;
            exportBtn.style.cursor = 'pointer';

        } catch (e) {
            addLog(`❗️ Error updating 3D graph: ${e.message}`);
        }
    }

    // --- Inspector Panel ---
    function updateInspector(node) {
        if (!node) return;
        let attrsHtml = '';
        for (const [key, value] of Object.entries(node)) {
            // Ignore 3d-force-graph internal positional and tracking properties
            if (['x', 'y', 'z', 'vx', 'vy', 'vz', 'index', 'color', '__indexColor'].includes(key)) continue;
            
            let displayVal = value;
            if (typeof value === 'object') displayVal = JSON.stringify(value);
            
            attrsHtml += `<div class="data-row"><span class="data-label">${key.replace(/_/g, ' ')}</span><span class="data-value">${displayVal}</span></div>`;
        }
        inspector.innerHTML = `<div class="inspector-header">${node.id}</div>${attrsHtml}`;
    }

    function resetInspector() {
        inspector.innerHTML = `<div class="no-selection"><i class="fa-solid fa-hand-pointer fa-2x" style="margin-bottom: 15px; display:block;"></i> Select a node in the graph</div>`;
    }

    // --- Event Listeners ---
    buildBtn.addEventListener('click', async () => {
        addLog('Requesting world model from Python...');
        try {
            const result = await window.electronAPI.buildWorldModel();
            if (result && result.success && result.graph) {
                addLog('✅ Received graph via direct response.');
                updateGraph(result.graph);
            } else if (result && !result.success) {
                addLog(`❗️ Build failed: ${result.message}`);
            }
        } catch (err) {
            addLog(`❗️ IPC Error: ${err.message}`);
        }
    });

    exportBtn.addEventListener('click', () => {
        addLog('Requesting graph export...');
        window.electronAPI.exportGraph();
    });

    window.electronAPI.onUpdateGraph(updateGraph);
    window.electronAPI.onLogMessage(addLog);

    // --- Initial Setup ---
    initializeGraph();
    addLog('System ready. Click "Build World Model" to start.');
});
