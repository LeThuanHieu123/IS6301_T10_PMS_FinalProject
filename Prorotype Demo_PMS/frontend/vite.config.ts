import path from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// `vite --mode alt-api` proxies to a second backend on :8001 (lets two sessions run side by side).
// `vite --mode e2e` proxies to the backend that the Playwright tests start on :8011 (e2e/conftest.py).
// `vite --mode launcher` (scripts/launcher.py) also proxies /launcher to the launcher, which shuts the demo down when the last tab closes.
export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': path.resolve(import.meta.dirname, './src') } },
  server: {
    proxy: {
      '/api': mode === 'alt-api' ? 'http://localhost:8001' : mode === 'e2e' ? 'http://127.0.0.1:8011' : 'http://localhost:8000',
      ...(mode === 'launcher' ? { '/launcher': 'http://127.0.0.1:5199' } : {}),
    },
  },
}))
