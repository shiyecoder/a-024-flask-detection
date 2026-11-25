/**
 * 用户状态管理（Pinia Store）
 * 管理用户登录状态、用户信息、Token、权限菜单等
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import request from '@/utils/request'
import router from '@/router'

export const useUserStore = defineStore('user', () => {
  // ===== 状态 =====

  /** 用户认证 Token */
  const token = ref(localStorage.getItem('token') || '')

  /** 用户基本信息 */
  const userInfo = ref({
    id: null,
    username: '',
    realName: '',
    role: '',
    avatar: ''
  })

  /** 用户拥有的菜单/权限列表 */
  const menus = ref([])

  // ===== 计算属性 =====

  /** 是否已登录 */
  const isLoggedIn = computed(() => !!token.value)

  /** 用户角色 */
  const userRole = computed(() => userInfo.value.role)

  /** 用户显示名称 */
  const displayName = computed(() => userInfo.value.realName || userInfo.value.username || '未登录')

  // ===== 方法 =====

  /**
   * 用户登录
   * @param {Object} loginForm - 登录表单 { username, password }
   * @returns {Promise} 登录结果
   */
  async function login(loginForm) {
    const res = await request.post('/auth/login', loginForm)
    // 保存 Token
    token.value = res.data.token
    localStorage.setItem('token', res.data.token)
    return res
  }

  /**
   * 获取当前用户信息
   * 登录后调用，拉取用户详情和权限菜单
   */
  async function getUserInfo() {
    try {
      const res = await request.get('/auth/info')
      userInfo.value = res.data.userInfo || res.data
      menus.value = res.data.menus || []
    } catch (error) {
      console.error('获取用户信息失败：', error)
      throw error
    }
  }

  /**
   * 用户登出
   * 清除本地状态和存储，跳转到登录页
   */
  function logout() {
    // 清除 Token
    token.value = ''
    localStorage.removeItem('token')

    // 重置用户信息
    userInfo.value = {
      id: null,
      username: '',
      realName: '',
      role: '',
      avatar: ''
    }
    menus.value = []

    // 跳转登录页
    router.push('/login')
  }

  /**
   * 修改密码
   * @param {Object} form - { oldPassword, newPassword }
   */
  async function changePassword(form) {
    return await request.put('/auth/password', form)
  }

  /**
   * 更新本地用户信息（用于头像/昵称即时回显）
   */
  function patchUserInfo(payload) {
    userInfo.value = {
      ...userInfo.value,
      ...payload
    }
  }

  // 导出状态和方法
  return {
    token,
    userInfo,
    menus,
    isLoggedIn,
    userRole,
    displayName,
    login,
    getUserInfo,
    logout,
    changePassword
    ,
    patchUserInfo
  }
})
