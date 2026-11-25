<!-- 
  后台管理布局组件
  左侧菜单栏 + 顶部导航 + 内容区域
  专业深蓝色+青色配色风格
-->
<template>
  <div class="layout-container">
    <!-- 左侧菜单栏 -->
    <div class="sidebar" :class="{ 'is-collapse': isCollapse }">
      <!-- Logo区域 -->
      <div class="logo-area">
        <img src="@/assets/logo.svg" alt="logo" class="logo-icon" v-if="!isCollapse" />
        <h1 class="logo-title" v-if="!isCollapse">区块链管理系统</h1>
        <span class="logo-mini" v-else>BC</span>
      </div>
      <!-- 菜单导航 -->
      <el-scrollbar class="menu-scrollbar">
        <el-menu
          :default-active="currentPath"
          :collapse="isCollapse"
          :unique-opened="true"
          background-color="#0a1929"
          text-color="#8899aa"
          active-text-color="#00bcd4"
          router
        >
          <!-- 首页 -->
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <template #title>系统首页</template>
          </el-menu-item>
          <!-- 动态菜单 -->
          <template v-for="menu in menuList" :key="menu.id">
            <!-- 有子菜单的目录 -->
            <el-sub-menu v-if="menu.children && menu.children.length" :index="menu.path">
              <template #title>
                <el-icon><component :is="menu.icon" /></el-icon>
                <span>{{ menu.menuName }}</span>
              </template>
              <el-menu-item
                v-for="child in menu.children"
                :key="child.id"
                :index="child.path"
              >
                <el-icon><component :is="child.icon" /></el-icon>
                <template #title>{{ child.menuName }}</template>
              </el-menu-item>
            </el-sub-menu>
            <!-- 没有子菜单的菜单项 -->
            <el-menu-item v-else :index="menu.path">
              <el-icon><component :is="menu.icon" /></el-icon>
              <template #title>{{ menu.menuName }}</template>
            </el-menu-item>
          </template>
        </el-menu>
      </el-scrollbar>
    </div>

    <!-- 右侧内容区 -->
    <div class="main-area" :class="{ 'sidebar-collapsed': isCollapse }">
      <!-- 顶部导航栏 -->
      <div class="header-bar">
        <div class="header-left">
          <!-- 折叠/展开按钮 -->
          <el-icon class="collapse-btn" @click="toggleCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <!-- 面包屑导航 -->
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="$route.meta.title">{{ $route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <!-- 用户信息下拉 -->
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" :src="userInfo.avatar || ''">
                {{ userInfo.nickname ? userInfo.nickname.charAt(0) : 'U' }}
              </el-avatar>
              <span class="username">{{ userInfo.nickname || userInfo.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="password">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
      <!-- 内容区域 -->
      <div class="content-area">
        <router-view />
      </div>

      <el-dialog v-model="profileVisible" title="个人中心" width="520px" destroy-on-close>
        <el-form :model="profileForm" label-width="90px">
          <el-form-item label="头像">
            <el-upload
              class="avatar-uploader"
              action="/api/upload/file"
              :show-file-list="false"
              :headers="uploadHeaders"
              :on-success="handleAvatarSuccess"
            >
              <el-avatar :size="64" :src="profileForm.avatar || ''">
                {{ (profileForm.nickname || profileForm.username || 'U').charAt(0) }}
              </el-avatar>
            </el-upload>
          </el-form-item>
          <el-form-item label="用户名">
            <el-input v-model="profileForm.username" disabled />
          </el-form-item>
          <el-form-item label="昵称">
            <el-input v-model="profileForm.nickname" placeholder="请输入昵称" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="profileForm.phone" placeholder="请输入手机号" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="profileVisible = false">取消</el-button>
          <el-button type="primary" @click="submitProfile">保存</el-button>
        </template>
      </el-dialog>

      <el-dialog v-model="passwordVisible" title="修改密码" width="460px" destroy-on-close>
        <el-form :model="passwordForm" label-width="90px">
          <el-form-item label="原密码">
            <el-input v-model="passwordForm.oldPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="passwordForm.newPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="确认密码">
            <el-input v-model="passwordForm.confirmPassword" type="password" show-password />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="passwordVisible = false">取消</el-button>
          <el-button type="primary" @click="submitPassword">确认</el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
/**
 * Layout布局组件
 * 管理侧边栏折叠状态、用户信息、菜单渲染
 */
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox, ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 菜单折叠状态
const isCollapse = ref(false)

// 当前路径（用于菜单高亮）
const currentPath = computed(() => route.path)

// 用户信息
const userInfo = computed(() => userStore.userInfo || {})
const uploadHeaders = computed(() => ({ Authorization: `Bearer ${localStorage.getItem('token') || ''}` }))

const profileVisible = ref(false)
const passwordVisible = ref(false)
const profileForm = reactive({ id: null, username: '', nickname: '', email: '', phone: '', avatar: '' })
const passwordForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

// 菜单列表（从用户权限获取）
const menuList = ref([
  {
    id: 1, menuName: '系统管理', path: '/system', icon: 'Setting',
    children: [
      { id: 2, menuName: '用户管理', path: '/system/user', icon: 'User' },
      { id: 3, menuName: '角色管理', path: '/system/role', icon: 'UserFilled' },
      { id: 4, menuName: '菜单管理', path: '/system/menu', icon: 'Menu' },
      { id: 5, menuName: '系统日志', path: '/system/log', icon: 'Document' }
    ]
  },
  {
    id: 10, menuName: 'AI Agent任务', path: '/agent', icon: 'Cpu',
    children: [
      { id: 11, menuName: '任务管理', path: '/agent/task', icon: 'List' },
      { id: 12, menuName: '任务调度', path: '/agent/schedule', icon: 'Timer' },
      { id: 13, menuName: 'AI智能分析', path: '/agent/analysis', icon: 'DataAnalysis' }
    ]
  },
  {
    id: 20, menuName: '区块链管理', path: '/blockchain', icon: 'Connection',
    children: [
      { id: 21, menuName: '节点管理', path: '/blockchain/node', icon: 'Monitor' },
      { id: 22, menuName: '区块浏览', path: '/blockchain/block', icon: 'Grid' },
      { id: 23, menuName: '智能合约', path: '/blockchain/contract', icon: 'Tickets' },
      { id: 24, menuName: '交易记录', path: '/blockchain/transaction', icon: 'Switch' }
    ]
  },
  {
    id: 30, menuName: '并发控制', path: '/concurrency', icon: 'Operation',
    children: [
      { id: 31, menuName: '策略配置', path: '/concurrency/strategy', icon: 'SetUp' },
      { id: 32, menuName: '并发监控', path: '/concurrency/monitor', icon: 'Odometer' }
    ]
  },
  {
    id: 40, menuName: '状态同步', path: '/state', icon: 'Refresh',
    children: [
      { id: 41, menuName: '状态快照', path: '/state/snapshot', icon: 'Camera' },
      { id: 42, menuName: '状态验证', path: '/state/verify', icon: 'CircleCheck' }
    ]
  },
  {
    id: 50, menuName: '安全审计', path: '/audit', icon: 'Shield',
    children: [
      { id: 51, menuName: '审计日志', path: '/audit/log', icon: 'Notebook' },
      { id: 52, menuName: '回滚记录', path: '/audit/rollback', icon: 'RefreshLeft' },
      { id: 53, menuName: '安全告警', path: '/audit/alert', icon: 'Warning' }
    ]
  }
])

// 切换菜单折叠
const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

// 下拉菜单命令处理
const handleCommand = (command) => {
  switch (command) {
    case 'logout':
      ElMessageBox.confirm('确定退出登录？', '提示', {
        type: 'warning'
      }).then(() => {
        userStore.logout()
        router.push('/login')
        ElMessage.success('已退出登录')
      }).catch(() => {})
      break
    case 'password':
      passwordForm.oldPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
      passwordVisible.value = true
      break
    case 'profile':
      Object.assign(profileForm, {
        id: userInfo.value.id,
        username: userInfo.value.username || '',
        nickname: userInfo.value.nickname || '',
        email: userInfo.value.email || '',
        phone: userInfo.value.phone || '',
        avatar: userInfo.value.avatar || ''
      })
      profileVisible.value = true
      break
  }
}

const handleAvatarSuccess = (res) => {
  if (res.code === 200) {
    profileForm.avatar = res.data?.url || ''
    userStore.patchUserInfo({ avatar: profileForm.avatar })
    ElMessage.success('头像上传成功')
  }
}

const submitProfile = async () => {
  if (!profileForm.id) return
  await request.put(`/user/${profileForm.id}`, {
    nickname: profileForm.nickname,
    email: profileForm.email,
    phone: profileForm.phone,
    avatar: profileForm.avatar,
    roleId: userInfo.value.roleId,
    status: userInfo.value.status
  })
  userStore.patchUserInfo({
    nickname: profileForm.nickname,
    email: profileForm.email,
    phone: profileForm.phone,
    avatar: profileForm.avatar
  })
  profileVisible.value = false
  ElMessage.success('个人信息已更新')
}

const submitPassword = async () => {
  if (!passwordForm.oldPassword || !passwordForm.newPassword) {
    ElMessage.warning('请完整填写密码')
    return
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  await userStore.changePassword({
    oldPassword: passwordForm.oldPassword,
    newPassword: passwordForm.newPassword
  })
  passwordVisible.value = false
  ElMessage.success('密码修改成功')
}

// 加载用户信息
onMounted(() => {
  if (!userStore.userInfo.id) {
    userStore.getUserInfo()
  }
})
</script>

<style scoped>
/* ===== 整体布局 ===== */
.layout-container {
  display: flex;
  height: 100vh;
  background-color: #f0f2f5;
}

/* ===== 左侧菜单栏 ===== */
.sidebar {
  width: 220px;
  background-color: #0a1929;
  transition: width 0.3s ease;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.15);
  position: relative;
  z-index: 30;
}
.sidebar.is-collapse {
  width: 64px;
}

/* Logo区域 */
.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  background: linear-gradient(135deg, #0d2137, #0a1929);
}
.logo-icon {
  width: 28px;
  height: 28px;
  margin-right: 10px;
}
.logo-title {
  font-size: 15px;
  color: #00bcd4;
  white-space: nowrap;
  font-weight: 600;
  letter-spacing: 1px;
}
.logo-mini {
  font-size: 18px;
  color: #00bcd4;
  font-weight: 700;
}

/* 菜单滚动区 */
.menu-scrollbar {
  flex: 1;
}
.el-menu {
  border-right: none;
}

/* ===== 右侧内容区 ===== */
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin-left: 0;
  transition: margin-left 0.3s ease;
  min-width: 0;
  position: relative;
  z-index: 1;
}

/* 顶部导航栏 */
.header-bar {
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  z-index: 10;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}
.collapse-btn {
  font-size: 20px;
  cursor: pointer;
  color: #333;
  transition: color 0.2s;
}
.collapse-btn:hover {
  color: #00bcd4;
}
.header-right {
  display: flex;
  align-items: center;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.2s;
}
.user-info:hover {
  background: #f5f7fa;
}
.username {
  font-size: 14px;
  color: #333;
}

.avatar-uploader {
  cursor: pointer;
}

/* 内容区域 */
.content-area {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}


</style>
