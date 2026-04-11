// main.js
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');
const { PythonShell } = require('python-shell');

let mainWindow;
// In-memory cache for the last built graph
let lastBuiltGraph = null;

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            nodeIntegration: false,
            contextIsolation: true,
        },
    });
    mainWindow.loadFile('index.html');
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
});
app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
});

// IPC Handler to build the world model for visualization
ipcMain.on('build-world-model', () => {
    mainWindow.webContents.send('log-message', '>>> Starting Python script to build world model...');

    const pythonPath = path.join(__dirname, '..', '..', '.venv', 'Scripts', 'python.exe');
    const scriptPath = path.join(__dirname, 'src', 'world_model_builder', 'main.py');

    const options = {
        pythonPath: pythonPath,
        pythonOptions: ['-u'],
        args: [] // No arguments needed
    };

    PythonShell.run(scriptPath, options).then(results => {
        if (results && results.length > 0) {
            try {
                lastBuiltGraph = JSON.parse(results[0]); // Cache the result
                mainWindow.webContents.send('log-message', 'Successfully built world model for visualization.');
                mainWindow.webContents.send('update-graph', lastBuiltGraph);
            } catch (e) {
                mainWindow.webContents.send('log-message', `[ERROR] Failed to parse JSON from Python: ${e.message}`);
                lastBuiltGraph = null; // Clear cache on error
            }
        } else {
            mainWindow.webContents.send('log-message', '[ERROR] Python script finished with no output.');
        }
    }).catch(err => {
        mainWindow.webContents.send('log-message', `[ERROR] Python script execution failed: ${err.message}`);
    });
});

// IPC Handler to export the last built graph to a file
ipcMain.on('export-graph', () => {
    if (!lastBuiltGraph) {
        mainWindow.webContents.send('log-message', '[ERROR] No graph has been built yet. Click "Build World Model" first.');
        return;
    }

    const outputPath = path.join(__dirname, '..', 'data', 'world_model.json');
    mainWindow.webContents.send('log-message', `>>> Exporting graph to ${outputPath}...`);

    try {
        // Ensure the directory exists
        fs.mkdirSync(path.dirname(outputPath), { recursive: true });
        // Write the cached graph data to the file
        fs.writeFileSync(outputPath, JSON.stringify(lastBuiltGraph, null, 4));
        mainWindow.webContents.send('log-message', `✅ Graph successfully exported to ${outputPath}`);
    } catch (err) {
        mainWindow.webContents.send('log-message', `[ERROR] Failed to write file: ${err.message}`);
    }
});
