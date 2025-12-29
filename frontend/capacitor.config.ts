import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.tonnom.tonapp',
  appName: 'Nom De Ton App',
  webDir: 'out',
  server: {
    androidScheme: 'http',
    cleartext: true,                     // ← LIGNE MAGIQUE 1
    allowNavigation: [
      '10.0.2.2',                        // ← LIGNE MAGIQUE 2 (émulateur)
      'localhost',                       // ← aussi utile
      '192.168.*.*'                      // ← optionnel : pour vrai téléphone sur même WiFi
    ]
  },
  plugins: {
    // ... tes autres plugins si tu en as
  }
};

export default config;
