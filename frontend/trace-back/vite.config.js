import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    proxy: {
      // Java后端接口
      '/api/users': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      '/api/sessions': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      '/api/messages': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      '/api/mistakes': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      '/api/files': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      '/api/statistics': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      },
      // Python后端接口
      '/api/chat': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/api/knowledge': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
}) 
