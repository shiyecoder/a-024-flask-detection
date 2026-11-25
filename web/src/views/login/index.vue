<!--
  登录页面
  专业商业风格，深蓝色+青色配色
  左侧系统介绍 + 右侧登录表单
-->
<template>
  <div class="login-container">
    <!-- 背景装饰粒子 -->
    <div class="bg-particles">
      <div class="particle" v-for="n in 20" :key="n" :style="particleStyle(n)"></div>
    </div>
    
    <div class="login-wrapper">
      <!-- 左侧系统介绍区域 -->
      <div class="login-banner">
        <div class="banner-content">
          <img src="@/assets/logo.svg" alt="logo" class="banner-logo" />
          <h1 class="banner-title">区块链并发控制管理系统</h1>
          <p class="banner-subtitle">面向AI Agent探测式负载的区块链并发控制机制</p>
          <div class="banner-features">
            <div class="feature-item">
              <el-icon :size="20"><Connection /></el-icon>
              <span>分布式区块链节点管理</span>
            </div>
            <div class="feature-item">
              <el-icon :size="20"><Cpu /></el-icon>
              <span>AI Agent智能任务调度</span>
            </div>
            <div class="feature-item">
              <el-icon :size="20"><Operation /></el-icon>
              <span>高效并发控制策略</span>
            </div>
            <div class="feature-item">
              <el-icon :size="20"><Shield /></el-icon>
              <span>完善的安全审计体系</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧登录表单 -->
      <div class="login-form-area">
        <div class="form-header">
          <h2>欢迎登录</h2>
          <p>请输入您的账号和密码</p>
        </div>
        <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" size="large">
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
              clearable
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>
          <el-form-item>
            <div class="form-options">
              <el-checkbox v-model="rememberMe">记住密码</el-checkbox>
            </div>
          </el-form-item>
          <el-form-item>
            <el-button
              type="primary"
              class="login-btn"
              :loading="loading"
              @click="handleLogin"
            >
              {{ loading ? '登录中...' : '登 录' }}
            </el-button>
          </el-form-item>
          <div class="form-footer">
            <span>还没有账号？</span>
            <router-link to="/register" class="register-link">立即注册</router-link>
          </div>
        </el-form>
      </div>
    </div>
    
    <!-- 底部版权 -->
    <div class="login-footer">
      <p>© 2024 区块链并发控制管理系统 All Rights Reserved</p>
    </div>
  </div>
</template>

<script setup>
/**
 * 登录页面逻辑
 * 处理登录表单验证和提交
 */
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 表单引用
const loginFormRef = ref(null)
// 加载状态
const loading = ref(false)
// 记住密码
const rememberMe = ref(false)

// 登录表单数据
const loginForm = reactive({
  username: 'admin',
  password: '123456'
})

// 表单验证规则
const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 20, message: '用户名长度2-20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度6-20个字符', trigger: 'blur' }
  ]
}

// 处理登录
const handleLogin = () => {
  loginFormRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      await userStore.login(loginForm)
      ElMessage.success('登录成功')
      router.push('/dashboard')
    } catch (error) {
      ElMessage.error(error.message || '登录失败，请检查用户名和密码')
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
/* ===== 登录页面容器 ===== */
.login-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a1929 0%, #0d2137 40%, #132f4c 100%);
  position: relative;
  overflow: hidden;
}

/* 背景粒子效果 */
.bg-particles {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  pointer-events: none;
}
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

/* 登录主体区域 */
.login-wrapper {
  display: flex;
  width: 900px;
  min-height: 520px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  z-index: 1;
}

/* ===== 左侧Banner ===== */
.login-banner {
  width: 420px;
  background: linear-gradient(135deg, #0d2137, #1a3a5c);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  position: relative;
}
.login-banner::after {
  content: '';
  position: absolute;
  top: 0; right: 0; bottom: 0;
  width: 1px;
  background: linear-gradient(to bottom, transparent, rgba(0, 188, 212, 0.3), transparent);
}
.banner-content {
  text-align: center;
  color: #fff;
}
.banner-logo {
  width: 70px;
  height: 70px;
  margin-bottom: 20px;
}
.banner-title {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 10px;
  letter-spacing: 1px;
}
.banner-subtitle {
  font-size: 13px;
  color: rgba(255,255,255,0.6);
  margin-bottom: 36px;
  line-height: 1.6;
}
.banner-features {
  text-align: left;
}
.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 18px;
  color: rgba(255, 255, 255, 0.85);
  font-size: 14px;
}
.feature-item .el-icon {
  color: #00bcd4;
}

/* ===== 右侧表单 ===== */
.login-form-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 50px 48px;
}
.form-header {
  margin-bottom: 32px;
}
.form-header h2 {
  font-size: 26px;
  color: #0d2137;
  margin-bottom: 8px;
  font-weight: 600;
}
.form-header p {
  font-size: 14px;
  color: #8899aa;
}
.form-options {
  display: flex;
  justify-content: space-between;
  width: 100%;
}
.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  background: linear-gradient(135deg, #00bcd4, #0097a7);
  border: none;
  border-radius: 8px;
  letter-spacing: 4px;
}
.login-btn:hover {
  background: linear-gradient(135deg, #00d4ef, #00acc1);
}
.form-footer {
  text-align: center;
  font-size: 14px;
  color: #8899aa;
}
.register-link {
  color: #00bcd4;
  text-decoration: none;
  margin-left: 4px;
  font-weight: 500;
}
.register-link:hover {
  color: #0097a7;
  text-decoration: underline;
}

/* 底部版权 */
.login-footer {
  position: absolute;
  bottom: 20px;
  color: rgba(255, 255, 255, 0.3);
  font-size: 12px;
  z-index: 1;
}
</style>
