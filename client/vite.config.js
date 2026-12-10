import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Dev server binds 0.0.0.0 so the sandbox preview proxy can reach it.
// /api, /uploads and /socket.io are proxied to the Express backend (:5000)
// exactly as described in the paper (§V-A).
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: true,
    proxy: {
      '/api': { target: 'http://127.0.0.1:5000', changeOrigin: true },
      '/uploads': { target: 'http://127.0.0.1:5000', changeOrigin: true },
      '/socket.io': { target: 'http://127.0.0.1:5000', ws: true, changeOrigin: true },
    },
  },
  build: { outDir: 'dist', sourcemap: false, chunkSizeWarningLimit: 900 },
});
