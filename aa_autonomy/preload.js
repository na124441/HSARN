const { contextBridge, ipcRenderer } = require('electron');

// Expose a safe, limited API to the renderer process (index.html) under the window.electronAPI object.
contextBridge.exposeInMainWorld('electronAPI', {
  // The 'evaluate' function on the frontend will call this, which in turn sends a message to the main process.
  evaluate: (args) => ipcRenderer.invoke('evaluate', args),
});