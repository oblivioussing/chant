import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  css: {
    preprocessorOptions: {
      scss: {
        additionalData: `@use "@/style/var.scss" as *;`
      }
    }
  },
  server: {
    host: true,
    port: 7002,
    proxy: {
      '/chant': {
        target: 'http://127.0.0.1:7000',
        changeOrigin: true
      }
    }
  }
})
