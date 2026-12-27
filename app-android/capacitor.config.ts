import type { CapacitorConfig } from '@capacitor/cli';

// Application Android FOOTPRO, jumelle de l'app iPhone (dépôt footpro-site, dossier app-ios).
// Elle affiche le site en ligne. « FootProApp » dans le User-Agent permet au site de la reconnaître :
// barre d'onglets en bas, aucun prix ni paiement (règles de Google Play). Ne pas retirer cette marque.
const config: CapacitorConfig = {
  appId: 'site.footpro.app',
  appName: 'FOOTPRO',
  webDir: 'www',
  appendUserAgent: 'FootProApp/1.0',
  backgroundColor: '#050d22',
  server: {
    url: 'https://footpro.site',
    cleartext: false,
    allowNavigation: ['footpro.site', 'www.footpro.site'],
    errorPath: 'hors-ligne.html',
  },
  plugins: { SystemBars: { style: 'DARK' } },
};

export default config;
