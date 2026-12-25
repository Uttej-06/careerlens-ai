import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';

const ort=JSON.parse(readFileSync(new URL('./node_modules/onnxruntime-web/package.json',import.meta.url),'utf8'));

export default defineConfig({
  base: '/careerlens-ai/',
  define: { __ORT_VERSION__: JSON.stringify(ort.version) },
  worker: { format: 'es' },
  build: { target: 'es2022', chunkSizeWarningLimit: 1800 },
});
