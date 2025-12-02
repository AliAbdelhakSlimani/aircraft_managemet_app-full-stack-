// main.js — Version finale propre et infaillible
const { app, BrowserWindow, ipcMain, dialog, Notification } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

let mainWindow;
let nextServer = null; // Pour lancer next start en prod

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    icon: path.join(__dirname, 'resources/icon.ico'),
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      webSecurity: false,
    },
  });

  // Splash screen
  const splash = new BrowserWindow({
    width: 800,
    height: 600,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    resizable: false,
  });
  splash.loadFile(path.join(__dirname, 'resources/splash.html'));

  const minSplashTime = 2800;
  const startTime = Date.now();

  // Chargement intelligent
  if (!app.isPackaged) {
    // Mode développement → on suppose que tu as lancé "next dev" toi-même
    mainWindow.loadURL('http://localhost:3000');
  } else {
    // Mode production → on lance next start nous-mêmes dans l'exe
    const port = 4050; // port interne (pas 3000 pour éviter conflits)
    nextServer = spawn('npx', ['next', 'start', '-p', port], {
      cwd: __dirname,
      stdio: 'ignore',
      detached: true,
    });
    nextServer.unref();

    mainWindow.loadURL(`http://localhost:${port}`);
  }

  // Affichage quand la page est prête
  mainWindow.once('ready-to-show', () => {
    const elapsed = Date.now() - startTime;
    const remaining = minSplashTime - elapsed;

    setTimeout(() => {
      splash.destroy();
      mainWindow.show();
      mainWindow.focus();
    }, remaining > 0 ? remaining : 0);
  });

  // Optionnel : ouvre les DevTools en dev
  //if (!app.isPackaged) {
    //mainWindow.webContents.openDevTools({ mode: 'detach' });
  //}
}

// ─────────────────────── App lifecycle ───────────────────────
app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
  if (nextServer) nextServer.kill();
  if (process.platform !== 'darwin') app.quit();
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) createWindow();
});

// ─────────────────────── IPC : Notifications ───────────────────────
ipcMain.handle('show-notification', async (event, { title, body }) => {
  if (Notification.isSupported()) {
    new Notification({
      title: title || 'AirManager Pro',
      body: body || '',
      icon: path.join(__dirname, 'resources/icon.ico'),
    }).show();
  }
});

// ─────────────────────── IPC : Ouvrir fichier ───────────────────────
ipcMain.handle('dialog:openFile', async () => {
  const result = await dialog.showOpenDialog({
    properties: ['openFile'],
    filters: [
      { name: 'Fichiers CSV', extensions: ['csv'] },
      { name: 'Fichiers JSON', extensions: ['json'] },
      { name: 'Fichiers texte', extensions: ['txt', 'log'] },
      { name: 'Tous les fichiers', extensions: ['*'] },
    ],
  });

  if (result.canceled || !result.filePaths.length) return { canceled: true };

  return {
    canceled: false,
    filePath: result.filePaths[0],
    fileName: path.basename(result.filePaths[0]),
  };
});

// ─────────────────────── IPC : Lire fichier ───────────────────────
ipcMain.handle('read-file', async (event, filePath) => {
  try {
    const content = await fs.promises.readFile(filePath, 'utf-8');
    return { success: true, content };
  } catch (err) {
    return { success: false, error: err.message };
  }
});