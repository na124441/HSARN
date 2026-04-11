const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1800,
    height: 1200,
    webPreferences: {
      // The preload script is the bridge between the browser world (renderer) and Node.js world (main)
      preload: path.join(__dirname, 'preload.js'),
      // These settings are recommended for security
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  mainWindow.loadFile('index.html');
  // For debugging, you can uncomment the line below to open developer tools
  // mainWindow.webContents.openDevTools();
}

app.whenReady().then(() => {
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

// This is the core of the backend. It listens for the 'evaluate' message from the frontend.
ipcMain.handle('evaluate', (event, args) => {
  // We return a Promise because running the Python script is an asynchronous operation.
  return new Promise((resolve, reject) => {
    const cliArgs = ['-m', 'src.cli', 'evaluate', '--disaster', args.disaster];

    // Conditionally add arguments based on what the frontend sends
    if (args.risk !== undefined && args.confidence !== undefined) {
      cliArgs.push('--risk', args.risk, '--confidence', args.confidence);
    } else if (args.modelPath && args.inputJson) {
      // These paths are relative to the project root, which we set in `cwd` below
      cliArgs.push('--model-path', args.modelPath, '--input-json', args.inputJson, '--device', args.device || 'cpu');
    }

    // Use 'python' if it's in your PATH. If you use a virtual environment, you might
    // need a more specific path like '../.venv/Scripts/python.exe'
    const pythonExecutable = 'python';

    // The `cwd` (current working directory) is crucial. We set it to the project root
    // so that paths like `hsarn/checkpoints/...` are resolved correctly.
    const pyProc = spawn(pythonExecutable, cliArgs, {
        cwd: __dirname,
        env: {
            ...process.env,
            PYTHONPATH: __dirname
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
          // The Python script might print logs before the JSON.
          // We find the first '{' to locate the start of the JSON output.
          const jsonStart = stdout.indexOf('{');
          if (jsonStart !== -1) {
            const jsonString = stdout.substring(jsonStart);
            resolve(JSON.parse(jsonString));
          } else {
            // If no JSON is found, reject with the error output.
            reject(new Error(`No JSON output from Python script. Stderr: ${stderr}`));
          }
        } catch (e) {
          reject(new Error(`Failed to parse JSON from Python script: ${e}. Output: ${stdout}. Stderr: ${stderr}`));
        }
      } else {
        // If the script exits with an error code, reject the promise.
        reject(new Error(`Python script exited with code ${code}: ${stderr}`));
      }
    });
  });
});