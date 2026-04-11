const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

let backgroundProcesses = [];

// Helper to get the correct python executable (prioritizing virtual env)
function getPythonExecutable() {
    const venvPath = path.join(__dirname, '.venv', 'Scripts', 'python.exe');
    if (fs.existsSync(venvPath)) {
        console.log(`Using Virtual Enivronment Python: ${venvPath}`);
        return venvPath;
    }
    return 'python'; // Fallback to system python
}

function startBackgroundServices() {
    console.log("--- Starting Background Python Services ---");
    
    // 1. Dashboard Polling API (hsarn_api.py)
    const apiPath = app.isPackaged ? path.join(process.resourcesPath, 'hsarn_api.py') : path.join(__dirname, 'hsarn_api.py');
    const apiProc = spawn(getPythonExecutable(), [apiPath]);
    apiProc.stdout.on('data', d => console.log(`[API]: ${d}`));
    apiProc.stderr.on('data', d => console.error(`[API ERR]: ${d}`));
    backgroundProcesses.push(apiProc);

    // 2. World Model Stream (world_model_builder/run.py)
    const wmbPath = app.isPackaged ? path.join(process.resourcesPath, 'world_model_builder', 'run.py') : path.join(__dirname, 'world_model_builder', 'run.py');
    let wmbCwd = app.isPackaged ? path.join(process.resourcesPath, 'world_model_builder') : path.join(__dirname, 'world_model_builder');
    const wmbProc = spawn(getPythonExecutable(), [wmbPath], { cwd: wmbCwd });
    wmbProc.stdout.on('data', d => console.log(`[WMB]: ${d}`));
    wmbProc.stderr.on('data', d => console.error(`[WMB ERR]: ${d}`));
    backgroundProcesses.push(wmbProc);

    // 3. Risk Assessment Engine
    const raePath = app.isPackaged ? process.resourcesPath : __dirname;
    const raeProc = spawn(getPythonExecutable(), ['-m', 'hsarn.risk_assessment_engine.main'], { 
        cwd: raePath,
        env: { ...process.env, PYTHONPATH: raePath } 
    });
    raeProc.stdout.on('data', d => console.log(`[RAE]: ${d}`));
    raeProc.stderr.on('data', d => console.error(`[RAE ERR]: ${d}`));
    backgroundProcesses.push(raeProc);
}

let mainWindow = null;

function createWindow() {
  // Create the browser window.
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      // Attach the preload script to the renderer process
      preload: path.join(__dirname, 'preload.js'),
      // Inject preload into sub-frames (iframes) so they get window.electronAPI
      nodeIntegrationInSubFrames: true,
      // Allow local file:// pages to access local http:// APIs
      webSecurity: false,
      allowRunningInsecureContent: true,
    },
  });

  // Load the root master command center
  mainWindow.loadFile(path.join(__dirname, 'index.html'));

  // You can uncomment the line below to open the DevTools on startup
  // for debugging.
  // mainWindow.webContents.openDevTools();
}

// This method will be called when Electron has finished
// initialization and is ready to create browser windows.
app.whenReady().then(() => {
  startBackgroundServices();
  createWindow();

  app.on('activate', function () {
    // On macOS it's common to re-create a window in the app when the
    // dock icon is clicked and there are no other windows open.
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('will-quit', () => {
    console.log("Shutting down background services...");
    backgroundProcesses.forEach(proc => {
        try {
            proc.kill();
        } catch (e) {
            console.error("Failed to kill process:", e);
        }
    });
});

// Quit when all windows are closed, except on macOS.
app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

// This block listens for the 'submit-sensor-data' event from the renderer process
// It replaces the basic file-writer with the actual HCIBackendHub python pipeline trigger
ipcMain.handle('submit-sensor-data', async (event, data) => {
    return new Promise((resolve, reject) => {
        const filePath = path.join(__dirname, 'data', 'sensor_data.json');
        try {
            // Ensure the 'data' directory exists
            const dirPath = path.dirname(filePath);
            if (!fs.existsSync(dirPath)) {
                fs.mkdirSync(dirPath, { recursive: true });
            }

            // Read existing data from the JSON file, or initialize an empty array
            let existingData = [];
            if (fs.existsSync(filePath)) {
                const fileContent = fs.readFileSync(filePath, 'utf-8');
                if (fileContent.trim() !== '') {
                    existingData = JSON.parse(fileContent);
                }
            }

            // Add the new data with a current timestamp
            const newData = { ...data, timestamp: new Date().toISOString() };
            existingData.push(newData);

            // Write the updated array back to the file with nice formatting
            fs.writeFileSync(filePath, JSON.stringify(existingData, null, 4));
            console.log("Data saved to sensor_data.json");
        } catch (error) {
            console.error('Failed to write to sensor_data.json', error);
        }

        console.log("Triggering Full HCI Pipeline...");
        const pythonScriptPath = app.isPackaged
            ? path.join(process.resourcesPath, 'HCI', 'run_pipeline.py')
            : path.join(__dirname, 'HCI', 'run_pipeline.py');

        // Pass the sensor data as a JSON string argument to the python script
        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath, JSON.stringify(data)]);

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (d) => {
            stdoutData += d.toString();
        });

        pythonProcess.stderr.on('data', (d) => {
            stderrData += d.toString();
            console.error(`[Pipeline Log]: ${d}`);
        });

        pythonProcess.on('close', (code) => {
            console.log(`Pipeline process exited with code ${code}`);
            try {
                // Find the JSON block in stdout
                const result = JSON.parse(stdoutData.trim());
                if (result.error) {
                    resolve({ success: false, message: result.error });
                } else {
                    resolve({ success: true, message: 'Pipeline executed successfully', full_result: result });
                }
            } catch (e) {
                resolve({ success: false, message: 'Failed to parse pipeline output', logs: stdoutData + '\nParse error: ' + e.message });
            }
        });
    });
});

ipcMain.handle('build-world-model', async (event) => {
    return new Promise((resolve, reject) => {
        console.log("Starting world model builder...");
        const pythonScriptPath = app.isPackaged
            ? path.join(process.resourcesPath, 'world_model_builder', 'src', 'world_model_builder', 'main.py')
            : path.join(__dirname, 'world_model_builder', 'src', 'world_model_builder', 'main.py');

        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath]);

        // Helper to push log messages back to the renderer
        const pushLog = (msg) => {
            // Send to current iframe (sender)
            if (event.sender && !event.sender.isDestroyed()) {
                event.sender.send('log-message', msg);
            }
            // ALSO send to master dashboard (broadcast)
            if (mainWindow && !mainWindow.isDestroyed()) {
                mainWindow.webContents.send('log-message', msg);
            }
        };

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (data) => {
            stdoutData += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            const msg = data.toString().trim();
            stderrData += msg;
            console.error(`[Python Log]: ${msg}`);
            pushLog(`[Python]: ${msg}`);
        });

        pythonProcess.on('close', (code) => {
            console.log(`Python process exited with code ${code}`);
            if (code !== 0) {
                pushLog(`❗️ World model builder failed (code ${code})`);
                resolve({ success: false, message: 'Python script failed', logs: stderrData });
            } else {
                try {
                    // Try to parse the stdout as JSON (the graph output)
                    const graph = JSON.parse(stdoutData);
                    // Push the graph back specifically to the sender (the iframe)
                    if (event.sender && !event.sender.isDestroyed()) {
                        event.sender.send('update-graph', graph);
                    }
                    pushLog('✅ World model built successfully. Graph updated.');
                    resolve({ success: true, graph: graph, logs: stderrData });
                } catch (e) {
                    pushLog(`❗️ Failed to parse graph output: ${e.message}`);
                    resolve({ success: false, message: 'Failed to parse graph output', logs: stderrData + '\nParse error: ' + e.message });
                }
            }
        });
    });
});

ipcMain.handle('export-graph', async () => {
    return new Promise((resolve) => {
        console.log("Export graph requested (no-op, graph displayed in UI)");
        // In a real scenario this would open a save dialog and write a JSON file.
        // For now, just acknowledge the request.
        resolve({ success: true, message: 'Graph data is displayed in the 3D visualization.' });
    });
});

ipcMain.handle('ingest-data', async () => {
    return new Promise((resolve, reject) => {
        console.log("Starting data ingestion...");
        const pythonScriptPath = app.isPackaged
            ? path.join(process.resourcesPath, 'ingestion', 'main.py')
            : path.join(__dirname, 'ingestion', 'main.py');

        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath]);

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (data) => {
            stdoutData += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            stderrData += data.toString();
            console.error(`[Python Log]: ${data}`);
        });

        pythonProcess.on('close', (code) => {
            console.log(`Python process exited with code ${code}`);
            if (code !== 0) {
                resolve({ success: false, message: 'Python script failed', logs: stderrData });
            } else {
                resolve({ success: true, message: 'Data ingestion complete', logs: stderrData });
            }
        });
    });
});

ipcMain.handle('calculate-risk', async () => {
    return new Promise((resolve, reject) => {
        console.log("Starting risk assessment...");
        const pythonScriptPath = app.isPackaged
            ? path.join(process.resourcesPath, 'risk_assessment_engine', 'main.py')
            : path.join(__dirname, 'hsarn', 'risk_assessment_engine', 'main.py');

        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath]);

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (data) => {
            stdoutData += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            stderrData += data.toString();
            console.error(`[Python Log]: ${data}`);
        });

        pythonProcess.on('close', (code) => {
            console.log(`Python process exited with code ${code}`);
            if (code !== 0) {
                resolve({ success: false, message: 'Python script failed', logs: stderrData });
            } else {
                try {
                    const result = JSON.parse(stdoutData);
                    resolve({ success: true, result: result, logs: stderrData });
                } catch (e) {
                    resolve({ success: false, message: 'Failed to parse risk assessment output', logs: stderrData + '\nParse error: ' + e.message });
                }
            }
        });
    });
});

ipcMain.handle('evaluate-risk', async (event, data) => {
    return new Promise((resolve, reject) => {
        console.log("Evaluating Standalone Action Risk...");
        const pythonScriptPath = app.isPackaged
            ? path.join(process.resourcesPath, 'hsarn', 'risk_assessment_engine', 'scripts', 'run_evaluator.py')
            : path.join(__dirname, 'hsarn', 'risk_assessment_engine', 'scripts', 'run_evaluator.py');

        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath, JSON.stringify(data)]);

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (d) => { stdoutData += d.toString(); });
        pythonProcess.stderr.on('data', (d) => { stderrData += d.toString(); });

        pythonProcess.on('close', (code) => {
            console.log(`Pipeline process exited with code ${code}`);
            try {
                const result = JSON.parse(stdoutData.trim());
                resolve(result); // Return the pre-structured payload directly
            } catch (e) {
                resolve({ success: false, message: 'Parse error', logs: stdoutData + '\n' + e.message });
            }
        });
    });
});

ipcMain.handle('get-autonomy-policy', async () => {
    return new Promise((resolve, reject) => {
        console.log("Getting autonomy policy...");
        const pythonScriptPath = path.join(__dirname, 'aa_autonomy', 'main.py');

        const pythonProcess = spawn(getPythonExecutable(), [pythonScriptPath]);

        let stdoutData = '';
        let stderrData = '';

        pythonProcess.stdout.on('data', (data) => {
            stdoutData += data.toString();
        });

        pythonProcess.stderr.on('data', (data) => {
            stderrData += data.toString();
            console.error(`[Python Log]: ${data}`);
        });

        pythonProcess.on('close', (code) => {
            console.log(`Python process exited with code ${code}`);
            if (code !== 0) {
                resolve({ success: false, message: 'Python script failed', logs: stderrData });
            } else {
                try {
                    const policy = JSON.parse(stdoutData);
                    resolve({ success: true, policy: policy, logs: stderrData });
                } catch (e) {
                    resolve({ success: false, message: 'Failed to parse autonomy policy output', logs: stderrData + '\nParse error: ' + e.message });
                }
            }
        });
    });
});

// --- Unified Handler for Autonomy Engine (from aa_autonomy/main.js) ---
ipcMain.handle('evaluate', (event, args) => {
    return new Promise((resolve, reject) => {
        const autonomyPath = path.join(__dirname, 'aa_autonomy');
        const cliArgs = ['-m', 'src.cli', 'evaluate', '--disaster', args.disaster];

        if (args.risk !== undefined && args.confidence !== undefined) {
            cliArgs.push('--risk', args.risk, '--confidence', args.confidence);
        } else if (args.modelPath && args.inputJson) {
            cliArgs.push('--model-path', args.modelPath, '--input-json', args.inputJson, '--device', args.device || 'cpu');
        }

        const pythonExecutable = getPythonExecutable();

        const pyProc = spawn(pythonExecutable, cliArgs, {
            cwd: autonomyPath,
            env: {
                ...process.env,
                PYTHONPATH: autonomyPath
            }
        });

        let stdout = '';
        let stderr = '';

        pyProc.stdout.on('data', (data) => {
            stdout += data.toString();
        });

        pyProc.stderr.on('data', (data) => {
            stderr += data.toString();
        });

        pyProc.on('close', (code) => {
            if (code === 0) {
                try {
                    const jsonStart = stdout.indexOf('{');
                    if (jsonStart !== -1) {
                        const jsonString = stdout.substring(jsonStart);
                        resolve(JSON.parse(jsonString));
                    } else {
                        reject(new Error(`No JSON output from Python script. Stderr: ${stderr}`));
                    }
                } catch (e) {
                    reject(new Error(`Failed to parse JSON from Python script: ${e}. Output: ${stdout}. Stderr: ${stderr}`));
                }
            } else {
                reject(new Error(`Python script exited with code ${code}: ${stderr}`));
            }
        });
    });
});
