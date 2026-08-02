import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    hmr: {
      overlay: false,
    },
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    // Generate source maps only in dev (reduces build size)
    sourcemap: false,
    // Increase the warning limit slightly since we have heavy pages
    chunkSizeWarningLimit: 500,
    rollupOptions: {
      output: {
        // Split vendor libs into cacheable chunks — updating app code won't bust React's cache
        manualChunks: {
          'vendor-react': ['react', 'react-dom'],
          'vendor-router': ['react-router-dom'],
          'vendor-query': ['@tanstack/react-query'],
          'vendor-libs': ['axios', 'zustand', 'zod', 'react-hook-form', '@hookform/resolvers'],
        },
      },
    },
  },
})
