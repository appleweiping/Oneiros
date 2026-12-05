import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The Ledger Console is a static bundle. `exante serve` serves ui/dist at '/', and in
// development Vite proxies /api to the same read-only API.
const apiTarget = process.env.EXANTE_API_URL || 'http://127.0.0.1:8765'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { '/api': { target: apiTarget, changeOrigin: false } },
  },
  preview: {
    port: 4173,
    proxy: { '/api': { target: apiTarget, changeOrigin: false } },
  },
})
