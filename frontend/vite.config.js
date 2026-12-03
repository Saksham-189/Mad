import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const android = mode === 'android-debug' || mode === 'android-release'
  const env = loadEnv(mode, process.cwd(), 'VITE_')
  const apiUrl = env.VITE_ANDROID_API_URL?.trim()
  if (android && apiUrl) {
    const url = new URL(apiUrl)
    const isLocalDebug = mode === 'android-debug' &&
      url.protocol === 'http:' &&
      ['10.0.2.2', '127.0.0.1', 'localhost'].includes(url.hostname)
    if ((!isLocalDebug && url.protocol !== 'https:') ||
        url.username || url.password || url.search || url.hash) {
      throw new Error('VITE_ANDROID_API_URL must be an HTTPS API base URL, or an allowed local HTTP address for debug builds.')
    }
  }
  return {
    base: android ? '/app/' : '/',
    plugins: [react()],
    server: {
      proxy: {
        '/api': {
          target: 'http://127.0.0.1:8000',
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ''),
        },
      },
    },
  }
})
