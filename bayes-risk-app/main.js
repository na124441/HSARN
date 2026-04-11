// main.js
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { computeRisk } = require('./logic');

function createWindow() {
  const win = new BrowserWindow({
    width: 1000,
    height: 720,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  win.loadFile('index.html');
}

// ----- IPC: UI -> Main (risk calculation) ---------------------------------
ipcMain.handle('compute-risk', async (event, evidence) => {
  // `evidence` is an object like { B_intact: 0.71, B_flood: 0.12, B_seismic: 0.24 }
  const result = await computeRisk(evidence); // returns { risk, explanation }
  return result;
});

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
