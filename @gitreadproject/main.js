const API_BASE = 'http://127.0.0.1:8000/api/v1';

// Assets for simulation
const FLEET_ASSETS = [
    { type: 'UAV-Alpha', model: 'Scout Drone' },
    { type: 'UGV-Delta', model: 'Ground Rover' },
    { type: 'UAV-Beta', model: 'Heavy Lifter' },
    { type: 'STAT-CMD', model: 'Command Relay' }
];

// Graph State
let activeNodes = [];

// DOM Elements
const clockEl = document.getElementById('clock');
const ingestForm = document.getElementById('ingest-form');
const btnTasking = document.getElementById('btn-trigger-tasking');
const statNodes = document.getElementById('stat-nodes');
const statRisk = document.getElementById('stat-risk');
const statPing = document.getElementById('stat-ping');
const radarScreen = document.getElementById('radar-screen');
const autonomyFeed = document.getElementById('autonomy-feed');

// Real-time Clock
function updateClock() {
    const now = new Date();
    clockEl.innerText = now.toISOString().split('T')[1].split('.')[0] + ' UTC';
}
setInterval(updateClock, 1000);
updateClock();

// API Helper
async function apiCall(endpoint, options = {}) {
    try {
        const res = await fetch(`${API_BASE}${endpoint}`, {
            headers: { 'Content-Type': 'application/json' },
            ...options
        });
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        return await res.json();
    } catch (e) {
        console.error('API Error:', e);
        return null;
    }
}

// Fetch System Status recursively
async function pollStatus() {
    const data = await apiCall('/status');
    if (data) {
        statNodes.innerText = data.node_count;
        statRisk.innerText = (data.risk * 100).toFixed(1) + '%';
        statRisk.style.color = data.risk > 0.5 ? 'var(--secondary)' : 'var(--primary-light)';
        statPing.innerText = new Date(data.last_update).toLocaleTimeString();
    }
    setTimeout(pollStatus, 5000);
}
pollStatus();

// Submit Sensor Data
ingestForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const sensor_id = document.getElementById('sensor_id').value;
    const sensor_type = document.getElementById('sensor_type').value;
    const value = parseFloat(document.getElementById('sensor_value').value);

    // Update active UI map mock
    renderRadarNode(sensor_id, value);

    const data = await apiCall('/input/submit', {
        method: 'POST',
        body: JSON.stringify({ sensor_id, sensor_type, value })
    });

    if (data) {
        const btn = document.querySelector('#ingest-form button');
        const origText = btn.innerHTML;
        btn.innerHTML = `<i class="fa-solid fa-check"></i> Transmitted`;
        btn.style.background = 'var(--success)';
        btn.style.color = '#fff';
        setTimeout(() => {
            btn.innerHTML = origText;
            btn.style.background = '';
            btn.style.color = '';
        }, 2000);
    }
});

// Mock Radar Rendering
function renderRadarNode(id, value) {
    let el = document.getElementById(`node-${id}`);
    if (!el) {
        el = document.createElement('div');
        el.id = `node-${id}`;
        el.className = 'asset-node';
        
        // Random position within inner radar rings
        const angle = Math.random() * Math.PI * 2;
        const radius = Math.random() * 100 + 20;
        
        el.style.left = `calc(50% + ${Math.cos(angle) * radius}px)`;
        el.style.top = `calc(50% + ${Math.sin(angle) * radius}px)`;
        
        radarScreen.appendChild(el);
        activeNodes.push({id, el});
    }
    
    if (value >= 0.5) {
        el.classList.add('danger');
    } else {
        el.classList.remove('danger');
    }
}

// Pre-populate some radar nodes
renderRadarNode('UAV-Alpha', 0.1);
renderRadarNode('UGV-Delta', 0.2);

// Generate Tasking
btnTasking.addEventListener('click', async () => {
    btnTasking.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Calculating...`;
    
    const data = await apiCall('/agent/tasking', {
        method: 'POST',
        body: JSON.stringify({
            assets: FLEET_ASSETS,
            scenario: "Immediate Threat Assessment"
        })
    });

    if (data && data.tasks) {
        autonomyFeed.innerHTML = '';
        data.tasks.forEach(task => {
            const isHighRisk = task.risk > 0.6;
            const el = document.createElement('div');
            el.className = `task-item ${isHighRisk ? 'high-risk' : ''}`;
            el.innerHTML = `
                <div class="task-header">
                    <span><i class="fa-solid ${isHighRisk ? 'fa-triangle-exclamation' : 'fa-robot'}"></i> ${task.asset_id}</span>
                    <span>Risk: ${(task.risk * 100).toFixed(0)}%</span>
                </div>
                <div class="task-body">${task.task}</div>
            `;
            autonomyFeed.appendChild(el);
        });
    }
    
    btnTasking.innerHTML = `<i class="fa-solid fa-bolt"></i> Generate Autonomy Plan`;
});
