import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: true,
    // GitHub Codespaces: az atiranyitott cim (xxx-5173.app.github.dev) is elerheto legyen
    allowedHosts: ['.app.github.dev'],
    // az /api hivasokat a backendnek adja tovabb, igy a bongeszonek egy origin van
    // (nincs CORS, es a bejelentkezesi suti automatikusan megy)
    proxy: {
      '/api': 'http://localhost:9000',
    },
  },
})
