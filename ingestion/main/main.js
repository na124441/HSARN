const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { PythonShell } = require('python-shell');

let mainWindow;
let pythonShell; // Changed from pythonProcess to pythonShell for clarity

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      // Warning: nodeIntegration and contextIsolation settings are insecure for production
      // For this internal tool, they are acceptable.
      nodeIntegration: true,
      contextIsolation: false,
      preload: path.join(__dirname, '../renderer/preload.js') // Optional: for secure IPC
    },
  });

  // Load the local HTML file from the renderer directory
  const indexPath = path.join(__dirname, '../renderer/index.html');
  mainWindow.loadFile(indexPath);

  mainWindow.on('closed', function () {
    mainWindow = null;
  });
}

// This function is now triggered by the UI via IPC
function startPythonSubprocess() {
    if (pythonShell) {
        console.log("Python script is already running.");
        return;
    }

    // Correctly point to the 'run.py' script in the world_model_builder directory
    const scriptPath = path.join(__dirname, '../../world_model_builder/run.py');
    const pythonPath = path.join(__dirname, '../../../.venv/Scripts/python.exe');

    console.log("Starting World Model Builder via run.py...");
    console.log("Script Path:", scriptPath);

    pythonShell = new PythonShell(scriptPath, {
        pythonPath: pythonPath,
        pythonOptions: ['-u'], // Force unbuffered output
        // Pass the correct arguments - just the 'start' command
        args: ['start']
    });

    // Log to the Electron main process console
    console.log('>>> Starting World Model Builder...');
    // Also send log to the renderer process to be displayed in the UI
    if(mainWindow) mainWindow.webContents.send('log-message', '>>> Starting World Model Builder...');

    pythonShell.on('message', (message) => {
        console.log(message);
        if(mainWindow) mainWindow.webContents.send('log-message', message);
    });
    pythonShell.on('stderr', (stderr) => {
        console.error(`[ERROR] ${stderr}`);
        if(mainWindow) mainWindow.webContents.send('log-message', `[ERROR] ${stderr}`);
    });
    pythonShell.on('close', () => {
        console.log('>>> World Model Builder process stopped.');
        if(mainWindow) mainWindow.webContents.send('log-message', '>>> World Model Builder process stopped.');
        pythonShell = null;
    });
}

// --- App Lifecycle ---

app.on('ready', () => {
  createWindow();
  // We no longer start Python automatically. We wait for the UI to be ready.
});

app.on('window-all-closed', () => {
  // Kill python process when app closes
  if (pythonShell) {
    pythonShell.kill();
  }
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// --- IPC Handlers ---

// Handle 'start-python' event from the UI
ipcMain.on('start-python', () => {
    startPythonSubprocess();
});

// Handle 'stop-python' event from the UI
ipcMain.on('stop-python', () => {
    if (pythonShell) {
        console.log("Stopping Python script...");
        pythonShell.kill();
        pythonShell = null;
    }
});
