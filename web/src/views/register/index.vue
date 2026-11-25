<!--
  注册页面
  与登录页面风格一致的专业注册表单
-->
<template>
  <div class="register-container">
    <!-- 背景装饰粒子 -->
    <div class="bg-particles">
      <div class="particle" v-for="n in 20" :key="n" :style="particleStyle(n)"></div>
    </div>

    <div class="register-wrapper">
      <!-- 左侧介绍区域 -->
      <div class="register-banner">
        <div class="banner-content">
          <img src="@/assets/logo.svg" alt="logo" class="banner-logo" />
          <h1 class="banner-title">加入区块链管理系统</h1>
          <p class="banner-subtitle">注册账号，开始您的区块链并发控制之旅</p>
          <div class="banner-stats">
            <div class="stat-item">
              <div class="stat-num">100+</div>
              <div class="stat-label">区块链节点</div>
            </div>
            <div class="stat-item">
              <div class="stat-num">50K+</div>
              <div class="stat-label">交易记录</div>
            </div>
            <div class="stat-item">
              <div class="stat-num">99.9%</div>
              <div class="stat-label">系统可用性</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧注册表单 -->
      <div class="register-form-area">
        <div class="form-header">
          <h2>创建账号</h2>
          <p>请填写以下信息完成注册</p>
        </div>
        <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules" size="large">
          <el-form-item prop="username">
            <el-input
              v-model="registerForm.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
              clearable
            />
          </el-form-item>
          <el-form-item prop="nickname">
            <el-input
              v-model="registerForm.nickname"
              placeholder="请输入昵称"
              :prefix-icon="Avatar"
              clearable
            />
          </el-form-item>
          <el-form-item prop="email">
            <el-input
              v-model="registerForm.email"
              placeholder="请输入邮箱"
              :prefix-icon="Message"
              clearable
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          <el-form-item prop="confirmPassword">
            <el-input
              v-model="registerForm.confirmPassword"
              type="password"
              placeholder="请确认密码"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleRegister"
            />
          </el-form-item>
          <el-form-item>
            <el-button
              type="primary"
              class="register-btn"
              :loading="loading"
              @click="handleRegister"
            >
              {{ loading ? '注册中...' : '立即注册' }}
            </el-button>
          </el-form-item>
          <div class="form-footer">
            <span>已有账号？</span>
            <router-link to="/login" class="login-link">立即登录</router-link>
          </div>
        </el-form>
      </div>
    </div>

    <div class="register-footer">
      <p>© 2024 区块链并发控制管理系统 All Rights Reserved</p>
    </div>
  </div>
</template>

<script setup>
/**
 * 注册页面逻辑
 * 处理注册表单验证、密码确认、提交注册请求
 */
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, Message, Avatar } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()

const registerFormRef = ref(null)
const loading = ref(false)

// 注册表单数据
const registerForm = reactive({
  username: '',
  nickname: '',
  email: '',
  password: '',
  confirmPassword: ''
})

// 确认密码的自定义验证
const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

// 表单验证规则
const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 20, message: '用户名长度2-20个字符', trigger: 'blur' }
  ],
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度6-20个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

// 处理注册
const handleRegister = () => {
  registerFormRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      const { confirmPassword, ...params } = registerForm
      await request.post('/auth/register', params)
      ElMessage.success('注册成功，请登录')
      router.push('/login')
    } catch (error) {
      ElMessage.error(error.message || '注册失败')
    } finally {
      loading.value = false
    }
  })
}

// 背景粒子动画样式
const particleStyle = (n) => {
  const size = Math.random() * 4 + 2
  return {
    width: size + 'px',
    height: size + 'px',
    left: Math.random() * 100 + '%',
    top: Math.random() * 100 + '%',
    animationDelay: Math.random() * 6 + 's',
    animationDuration: (Math.random() * 10 + 10) + 's'
  }
}
</script>

<style scoped>
/* 复用登录页面的样式结构 */
.register-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a1929 0%, #0d2137 40%, #132f4c 100%);
  position: relative;
  overflow: hidden;
}
.bg-particles { position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; }
.particle {
  position: absolute;
  background: rgba(0, 188, 212, 0.3);
  border-radius: 50%;
  animation: float linear infinite;
}
@keyframes float {
  0%, 100% { transform: translateY(0) translateX(0); opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  50% { transform: translateY(-100px) translateX(30px); }
}
.register-wrapper {
  display: flex;
  width: 900px;
  min-height: 580px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  z-index: 1;
}
.register-banner {
  width: 400px;
  background: linear-gradient(135deg, #0d2137, #1a3a5c);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}
.banner-content { text-align: center; color: #fff; }
.banner-logo { width: 60px; height: 60px; margin-bottom: 20px; }
.banner-title { font-size: 22px; font-weight: 600; margin-bottom: 10px; }
.banner-subtitle { font-size: 13px; color: rgba(255,255,255,0.6); margin-bottom: 36px; }
.banner-stats { display: flex; gap: 24px; justify-content: center; }
.stat-item { text-align: center; }
.stat-num { font-size: 24px; font-weight: 700; color: #00bcd4; }
.stat-label { font-size: 12px; color: rgba(255,255,255,0.5); margin-top: 4px; }
.register-form-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 40px 48px;
}
.form-header { margin-bottom: 24px; }
.form-header h2 { font-size: 26px; color: #0d2137; margin-bottom: 8px; font-weight: 600; }
.form-header p { font-size: 14px; color: #8899aa; }
.register-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  background: linear-gradient(135deg, #00bcd4, #0097a7);
  border: none;
  border-radius: 8px;
  letter-spacing: 4px;
}
.register-btn:hover { background: linear-gradient(135deg, #00d4ef, #00acc1); }
.form-footer { text-align: center; font-size: 14px; color: #8899aa; }
.login-link { color: #00bcd4; text-decoration: none; margin-left: 4px; font-weight: 500; }
.login-link:hover { color: #0097a7; text-decoration: underline; }
.register-footer {
  position: absolute;
  bottom: 20px;
  color: rgba(255, 255, 255, 0.3);
  font-size: 12px;
  z-index: 1;
}
</style>
