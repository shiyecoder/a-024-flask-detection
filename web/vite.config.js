/**
 * Vite 构建配置
 * - 开发服务器端口：5175
 * - 后端 API 代理：http://localhost:8081
 */
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],

  // 开发服务器配置
  server: {
    port: 5175,       // 前端开发服务器端口
    open: true,        // 启动时自动打开浏览器
    host: '0.0.0.0',   // 允许局域网访问

    // 代理配置：将 /api 请求转发到后端服务
    proxy: {
      '/api': {
        target: 'http://localhost:8081',  // 后端服务地址
        changeOrigin: true               // 修改请求头中的 Origin
      }
    }
  },

  // 路径别名配置
  resolve: {
    alias: {
      '@': '/src'  // @ 指向 src 目录
    }
  }
})
