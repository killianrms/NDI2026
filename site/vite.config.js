import { defineConfig } from 'vite';

export default defineConfig({
  // Chemins relatifs : le site fonctionne aussi depuis un sous-dossier.
  base: './',
  build: { chunkSizeWarningLimit: 800 },
});
