import { defineConfig } from 'vite';

export default defineConfig({
  base: '/careerlens-ai/',
  worker: { format: 'es' },
  build: { target: 'es2022', chunkSizeWarningLimit: 1800 },
});
