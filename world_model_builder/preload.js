// preload.js
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
    // --- Actions ---
    buildWorldModel: () => ipcRenderer.invoke('build-world-model'),
    exportGraph: () => ipcRenderer.invoke('export-graph'),

    // --- Event Listeners ---
    onLogMessage: (callback) => ipcRenderer.on('log-message', (_event, value) => callback(value)),
    onUpdateGraph: (callback) => ipcRenderer.on('update-graph', (_event, value) => callback(value)),
});
