const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  openFileDialog: () => ipcRenderer.invoke('dialog:openFile'),
  readFile: (filePath) => ipcRenderer.invoke('read-file', filePath),
  showNotification: (options) => ipcRenderer.invoke('show-notification', options),  // Nouveau : pour notifications
});