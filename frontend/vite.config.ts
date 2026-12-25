import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    proxy: {
      '/api/': {
        target: `http://127.0.0.1:${process.env.CRM2_API_PORT || '8000'}`,
        // Keep Host aligned with the browser's Origin for Django CSRF checks.
        changeOrigin: false,
      },
    },
    fs: { strict: true, allow: [process.cwd()] },
  },
})
