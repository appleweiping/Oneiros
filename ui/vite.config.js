import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Oneiros Studio static bundle. `oneiros serve` mounts ui/dist at '/', and during
// local development Vite proxies /api (including /api/stream SSE) to the FastAPI backend.
const apiTarget = process.env.ONEIROS_API_URL || 'http://127.0.0.1:8765'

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
