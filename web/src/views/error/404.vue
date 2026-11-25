<!--
  404页面 - 页面未找到
  专业简洁的错误页面
-->
<template>
  <div class="not-found-container">
    <div class="not-found-content">
      <div class="error-code">404</div>
      <div class="error-title">页面未找到</div>
      <div class="error-desc">抱歉，您访问的页面不存在或已被移除</div>
      <el-button type="primary" size="large" @click="goHome" class="back-btn">
        返回首页
      </el-button>
    </div>
  </div>
</template>

<script setup>
/**
 * 404页面组件
 * 当用户访问不存在的路由时展示
 */
import { useRouter } from 'vue-router'

const router = useRouter()

// 返回首页
const goHome = () => {
  router.push('/dashboard')
}
</script>

<style scoped>
.not-found-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0a1929, #0d2137);
}
.not-found-content {
  text-align: center;
}
.error-code {
  font-size: 120px;
  font-weight: 800;
  background: linear-gradient(135deg, #00bcd4, #0097a7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  line-height: 1;
  margin-bottom: 16px;
}
.error-title {
  font-size: 28px;
  color: #fff;
  margin-bottom: 12px;
  font-weight: 600;
}
.error-desc {
  font-size: 14px;
  color: rgba(255,255,255,0.5);
  margin-bottom: 32px;
}
.back-btn {
  background: linear-gradient(135deg, #00bcd4, #0097a7);
  border: none;
  padding: 12px 40px;
  font-size: 15px;
  border-radius: 8px;
}
</style>
