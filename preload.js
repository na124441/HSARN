const { contextBridge, ipcRenderer } = require('electron');

// Expose a secure API to the renderer process (your index.html and prototype2.html)
contextBridge.exposeInMainWorld('electronAPI', {
  // Invoke-style calls (request-response)
  submitSensorData: (data) => ipcRenderer.invoke('submit-sensor-data', data),
  buildWorldModel: () => ipcRenderer.invoke('build-world-model'),
  ingestData: () => ipcRenderer.invoke('ingest-data'),
  calculateRisk: () => ipcRenderer.invoke('calculate-risk'),
  evaluateRisk: (data) => ipcRenderer.invoke('evaluate-risk', data),
  getAutonomyPolicy: () => ipcRenderer.invoke('get-autonomy-policy'),
  exportGraph: () => ipcRenderer.invoke('export-graph'),
  evaluate: (args) => ipcRenderer.invoke('evaluate', args),

  // Push-based listeners (main -> renderer)
  onUpdateGraph: (callback) => ipcRenderer.on('update-graph', (_event, data) => callback(data)),
  onLogMessage: (callback) => ipcRenderer.on('log-message', (_event, msg) => callback(msg)),
});