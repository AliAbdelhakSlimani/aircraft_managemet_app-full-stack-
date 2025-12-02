// types/electron.d.ts
interface ElectronFileDialogResult {
  canceled: boolean;
  filePath: string;     // ← plus jamais undefined quand canceled = false
  fileName: string;
}

interface ElectronReadResult {
  success: boolean;
  content?: string;
  error?: string;
}

interface ElectronAPI {
  openFileDialog: () => Promise<ElectronFileDialogResult>;
  readFile: (filePath: string) => Promise<ElectronReadResult>;
  showNotification: (options: { title: string; body: string }) => Promise<void>;
}

declare global {
  interface Window {
    electronAPI?: ElectronAPI;
  }
}

export {};