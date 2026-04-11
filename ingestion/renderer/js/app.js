/**
 * HSARN Terminal Interface Logic
 * Implements data handling and Knowledge Graph visualization.
 */

// =================================================================
// INPUT LOGIC
// =================================================================

const unitMap = {
    'seismic': 'MAG',
    'thermal': '°C',
    'radiation': 'mSv',
    'structural': '%',
    'air_quality': 'AQI',
    'water_level': 'M'
};

function updateUnit() {
    const type = document.getElementById('inp-sensor-type').value;
    const unitDisplay = document.getElementById('unit-display');
    if(unitDisplay) unitDisplay.textContent = unitMap[type] || 'VAL';
}

function logToConsole(message, type = 'info', targetId = 'status-log') {
    const logContainer = document.getElementById(targetId);
    if (!logContainer) return;

    const logLine = document.createElement('div');
    logLine.classList.add('log-line');
    if (type === 'error') logLine.classList.add('error');

    const now = new Date();
    logLine.textContent = `> [${now.toLocaleTimeString()}] ${message}`;
    logContainer.appendChild(logLine);
    logContainer.scrollTop = logContainer.scrollHeight;
}

async function submitInput() {
    const idInput = document.getElementById('inp-sensor-id');
    const typeInput = document.getElementById('inp-sensor-type');
    const valueInput = document.getElementById('inp-sensor-value');
    const btn = document.getElementById('btn-submit');

    const id = idInput.value.trim();
    const type = typeInput.value;
    const valStr = valueInput.value.trim();

    if (!id || !valStr) {
        logToConsole("ERROR: MISSING REQUIRED FIELDS", 'error');
        return;
    }

    const val = parseFloat(valStr);

    btn.disabled = true;
    btn.querySelector('.btn-text').textContent = "TRANSMITTING...";
    logToConsole(`INITIATING UPLINK: ${id} (${type}) -> ${val}`);

    try {
        const response = await fetch('http://127.0.0.1:8000/api/v1/input/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sensor_id: id, sensor_type: type, value: val })
        });

        if (!response.ok) throw new Error(`SERVER REJECTED: ${response.status}`);

        const result = await response.json();
        logToConsole(`SUCCESS: DATA ACCEPTED BY CORE`, 'success');
        valueInput.value = '';
        valueInput.focus();

    } catch (error) {
        logToConsole(`TRANSMISSION FAILED: ${error.message}`, 'error');
    } finally {
        btn.disabled = false;
        btn.querySelector('.btn-text').textContent = "INITIATE TRANSMISSION";
    }
}

// =================================================================
// SIGMA.JS GRAPH VISUALIZATION (DIGITAL TWIN)
// =================================================================

let sigmaInstance;
let graph;

async function initMap() {
    const container = document.getElementById('map-container');
    if (!container) return;

    // Ensure dependencies are loaded
    if (!window.graphology || !window.Sigma) {
        logToConsole("GRAPH ENGINE NOT LOADED", 'error', 'graph-log');
        return;
    }

    // Only initialize once
    if (!sigmaInstance) {
        const Graph = window.graphology.Graph;
        graph = new Graph();

        // Initialize Sigma
        // Note: Sigma v2/v3 constructor usage
        try {
            sigmaInstance = new window.Sigma(graph, container, {
                allowInvalidContainer: true,
                renderEdgeLabels: true
            });
            logToConsole("KNOWLEDGE GRAPH RENDERER ACTIVE", 'info', 'graph-log');
        } catch (e) {
            logToConsole(`RENDERER ERROR: ${e.message}`, 'error', 'graph-log');
            return;
        }
    }

    // Fetch data
    fetchGraphData();
}

async function fetchGraphData() {
    logToConsole("FETCHING WORLD GRAPH...", 'info', 'graph-log');

    try {
        const response = await fetch('http://127.0.0.1:8000/api/v1/map/view');
        if (!response.ok) throw new Error("API Connection Failed");

        const data = await response.json();
        updateGraph(data.nodes);
        logToConsole(`GRAPH SYNC COMPLETE: ${data.count} NODES`, 'success', 'graph-log');

    } catch (e) {
        logToConsole(`GRAPH SYNC FAILED: ${e.message}`, 'error', 'graph-log');
    }
}

function updateGraph(nodesData) {
    if (!graph) return;

    graph.clear(); // Simple refresh strategy

    // Add nodes
    nodesData.forEach((node, index) => {
        // Use provided position or fallback to random layout for visualization
        // In a real app, lat/lon would be projected to x/y
        let x, y;

        // Simple projection: Use existing pos if available and scaled, else random
        // node.position is [lon, lat, z]
        if (node.position && node.position.length >= 2) {
            // Scale lat/lon to visible canvas area approx
            x = (node.position[0] || Math.random() * 10) * 10;
            y = (node.position[1] || Math.random() * 10) * 10;
        } else {
            x = Math.random() * 100;
            y = Math.random() * 100;
        }

        // Color coding
        let color = '#999';
        if (node.type === 'sensor') color = '#e53935'; // Red
        if (node.type === 'building') color = '#1a73e8'; // Blue
        if (node.type === 'mock') color = '#4caf50'; // Green

        if (!graph.hasNode(node.id)) {
            graph.addNode(node.id, {
                x: x,
                y: y,
                size: 5,
                label: node.id,
                color: color
            });
        }
    });

    // Example: Add a central hub node to show connectivity (since we don't have edges yet)
    if (nodesData.length > 0) {
        const hubId = "HSARN-CORE";
        if (!graph.hasNode(hubId)) {
            graph.addNode(hubId, { x: 50, y: 50, size: 10, color: '#fff', label: "CORE SYSTEM" });
        }

        nodesData.forEach(node => {
            if (!graph.hasEdge(hubId, node.id)) {
                graph.addEdge(hubId, node.id, { color: '#333', size: 1 });
            }
        });
    }
}

// =================================================================
// INITIALIZATION
// =================================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log("HSARN Input Module Initialized");

    const btnSubmit = document.getElementById('btn-submit');
    if (btnSubmit) btnSubmit.addEventListener('click', submitInput);

    updateUnit();
});
