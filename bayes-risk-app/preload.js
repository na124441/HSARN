// preload.js
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  computeRisk: (evidence) => ipcRenderer.invoke('compute-risk', evidence)
});
