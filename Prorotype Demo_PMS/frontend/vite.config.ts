import path from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// `vite --mode alt-api` proxies to a second backend on :8001 (lets two sessions run side by side).
// `vite --mode e2e` proxies to the backend that the Playwright tests start on :8011 (e2e/conftest.py).
// `vite --mode launcher` (scripts/launcher.py) also proxies /launcher to the launcher, which shuts the demo down when the last tab closes.
// `vite preview` (the launcher serves the production build, CR-028 mục 6) uses the same proxy as the dev server.
// The build splits the code: one file per screen (main.tsx loads screens with lazy()) and the big libraries in their own
// files, so the first screen only downloads what it shows (CR-028 mục 6).
export default defineConfig(({ mode }) => {
  const proxy = {
    '/api': mode === 'alt-api' ? 'http://localhost:8001' : mode === 'e2e' ? 'http://127.0.0.1:8011' : 'http://localhost:8000',
    ...(mode === 'launcher' ? { '/launcher': 'http://127.0.0.1:5199' } : {}),
  }
  return {
    plugins: [react(), tailwindcss()],
    resolve: { alias: { '@': path.resolve(import.meta.dirname, './src') } },
    server: { proxy },
    preview: { proxy },
    build: {
      rolldownOptions: {
        output: {
          codeSplitting: {
            groups: [
              { name: 'react', test: /node_modules[\\/](react|react-dom|scheduler|react-router)[\\/]/ },
              { name: 'radix', test: /node_modules[\\/](radix-ui|@radix-ui)[\\/]/ },
              { name: 'editor', test: /node_modules[\\/](@tiptap|prosemirror-[^\\/]+)[\\/]/ },
              { name: 'charts', test: /node_modules[\\/](recharts|d3-[^\\/]+|victory-vendor)[\\/]/ },
            ],
          },
        },
      },
    },
  }
})
