/**
 * Axios 请求封装
 * - baseURL: /api（通过 Vite 代理转发到后端 8081 端口）
 * - 请求拦截器：自动在 Header 中携带 Token
 * - 响应拦截器：统一处理错误，提示用户
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

// 创建 Axios 实例
const request = axios.create({
  baseURL: '/api',     // 所有请求以 /api 为前缀，由 Vite 代理转发
  timeout: 15000,      // 请求超时时间：15 秒
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 请求拦截器
 * 在每个请求发送前，自动从 localStorage 中读取 token 并放入 Header
 */
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('请求发送失败：', error)
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器
 * 统一处理后端返回的错误码，给用户友好提示
 */
request.interceptors.response.use(
  (response) => {
    const res = response.data

    // 如果后端返回的 code 不为 200，视为业务错误
    if (res.code !== undefined && res.code !== 200) {
      ElMessage.error(res.msg || res.message || '请求失败，请稍后重试')

      // 401：未授权，跳转登录页
      if (res.code === 401) {
        localStorage.removeItem('token')
        router.push('/login')
      }

      return Promise.reject(new Error(res.msg || res.message || '业务错误'))
    }

    // 正常返回数据
    return res
  },
  (error) => {
    // HTTP 状态码级别的错误处理
    const status = error.response?.status
    const messageMap = {
      400: '请求参数错误',
      401: '登录已过期，请重新登录',
      403: '没有操作权限',
      404: '请求的资源不存在',
      500: '服务器内部错误',
      502: '网关错误',
      503: '服务暂不可用'
    }

    const msg = messageMap[status] || `连接错误：${error.message}`
    ElMessage.error(msg)

    // 401 状态码跳转登录
    if (status === 401) {
      localStorage.removeItem('token')
      router.push('/login')
    }

    return Promise.reject(error)
  }
)

export default request
