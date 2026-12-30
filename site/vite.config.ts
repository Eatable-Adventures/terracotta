import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { fileURLToPath } from 'node:url'

// The site reads tokens, maps and geometry from the repository root, so it never keeps its own copy.
export default defineConfig({
  base: './',
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)), '@ds': fileURLToPath(new URL('..', import.meta.url)) } },
  server: { fs: { allow: ['..'] } },
  build: { chunkSizeWarningLimit: 1600 },
})
