const { contextBridge, ipcRenderer } = require('electron');

// Expose a safe, limited API to the renderer process
contextBridge.exposeInMainWorld('electronAPI', {
  startPython: () => ipcRenderer.send('start-python'),
  stopPython: () => ipcRenderer.send('stop-python'),
  onLogMessage: (callback) => ipcRenderer.on('log-message', (event, ...args) => callback(...args))
});
