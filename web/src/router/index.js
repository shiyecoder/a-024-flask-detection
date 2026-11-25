/**
 * Vue Router 路由配置
 * - 登录/注册为独立页面（无 Layout）
 * - 其余后台页面均在 Layout 组件内展示
 * - 路由守卫：未登录自动跳转到登录页
 */
import { createRouter, createWebHistory } from 'vue-router'

// Layout 布局组件（侧边栏 + 顶栏 + 内容区）
const Layout = () => import('@/layout/index.vue')

// ===== 路由表 =====
const routes = [
  // ---------- 独立页面（无 Layout） ----------
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', noAuth: true }   // noAuth: 不需要登录即可访问
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/register/index.vue'),
    meta: { title: '注册', noAuth: true }
  },

  // ---------- 后台页面（统一使用单一 Layout 布局） ----------
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      // 首页仪表盘
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '系统首页', icon: 'HomeFilled' }
      },

      // ----- 系统管理 -----
      {
        path: 'system/user',
        name: 'SystemUser',
        component: () => import('@/views/system/user/index.vue'),
        meta: { title: '用户管理', icon: 'User' }
      },
      {
        path: 'system/role',
        name: 'SystemRole',
        component: () => import('@/views/system/role/index.vue'),
        meta: { title: '角色管理', icon: 'UserFilled' }
      },
      {
        path: 'system/menu',
        name: 'SystemMenu',
        component: () => import('@/views/system/menu/index.vue'),
        meta: { title: '菜单管理', icon: 'Menu' }
      },
      {
        path: 'system/log',
        name: 'SystemLog',
        component: () => import('@/views/system/log/index.vue'),
        meta: { title: '系统日志', icon: 'Document' }
      },

      // ----- AI Agent 任务 -----
      {
        path: 'agent/task',
        name: 'AgentTask',
        component: () => import('@/views/agent/task/index.vue'),
        meta: { title: '任务管理', icon: 'List' }
      },
      {
        path: 'agent/schedule',
        name: 'AgentSchedule',
        component: () => import('@/views/agent/schedule/index.vue'),
        meta: { title: '任务调度', icon: 'Timer' }
      },
      {
        path: 'agent/analysis',
        name: 'AgentAnalysis',
        component: () => import('@/views/agent/analysis/index.vue'),
        meta: { title: 'AI智能分析', icon: 'DataAnalysis' }
      },

      // ----- 区块链管理 -----
      {
        path: 'blockchain/node',
        name: 'BlockchainNode',
        component: () => import('@/views/blockchain/node/index.vue'),
        meta: { title: '节点管理', icon: 'Monitor' }
      },
      {
        path: 'blockchain/block',
        name: 'BlockchainBlock',
        component: () => import('@/views/blockchain/block/index.vue'),
        meta: { title: '区块浏览', icon: 'Grid' }
      },
      {
        path: 'blockchain/contract',
        name: 'BlockchainContract',
        component: () => import('@/views/blockchain/contract/index.vue'),
        meta: { title: '智能合约', icon: 'Tickets' }
      },
      {
        path: 'blockchain/transaction',
        name: 'BlockchainTransaction',
        component: () => import('@/views/blockchain/transaction/index.vue'),
        meta: { title: '交易记录', icon: 'Switch' }
      },

      // ----- 并发控制 -----
      {
        path: 'concurrency/strategy',
        name: 'ConcurrencyStrategy',
        component: () => import('@/views/concurrency/strategy/index.vue'),
        meta: { title: '策略配置', icon: 'SetUp' }
      },
      {
        path: 'concurrency/monitor',
        name: 'ConcurrencyMonitor',
        component: () => import('@/views/concurrency/monitor/index.vue'),
        meta: { title: '并发监控', icon: 'Odometer' }
      },

      // ----- 状态管理 -----
      {
        path: 'state/snapshot',
        name: 'StateSnapshot',
        component: () => import('@/views/state/snapshot/index.vue'),
        meta: { title: '状态快照', icon: 'Camera' }
      },
      {
        path: 'state/verify',
        name: 'StateVerify',
        component: () => import('@/views/state/verify/index.vue'),
        meta: { title: '状态验证', icon: 'CircleCheck' }
      },

      // ----- 审计安全 -----
      {
        path: 'audit/log',
        name: 'AuditLog',
        component: () => import('@/views/audit/log/index.vue'),
        meta: { title: '审计日志', icon: 'Notebook' }
      },
      {
        path: 'audit/rollback',
        name: 'AuditRollback',
        component: () => import('@/views/audit/rollback/index.vue'),
        meta: { title: '回滚记录', icon: 'RefreshLeft' }
      },
      {
        path: 'audit/alert',
        name: 'AuditAlert',
        component: () => import('@/views/audit/alert/index.vue'),
        meta: { title: '安全告警', icon: 'Warning' }
      }
    ]
  },

  // ---------- 404 页面 ----------
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '页面不存在', noAuth: true }
  }
]

// ===== 创建路由实例 =====
const router = createRouter({
  history: createWebHistory(),   // HTML5 History 模式
  routes,
  // 路由切换时滚动到顶部
  scrollBehavior() {
    return { top: 0 }
  }
})

// ===== 全局路由守卫 =====
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title
    ? `${to.meta.title} - 区块链负载管理系统`
    : '区块链负载管理系统'

  const token = localStorage.getItem('token')

  // 不需要登录的页面（如登录、注册），直接放行
  if (to.meta.noAuth) {
    // 如果已登录还访问登录页，重定向到首页
    if (token && to.path === '/login') {
      next('/')
    } else {
      next()
    }
    return
  }

  // 需要登录的页面，检查 Token
  if (token) {
    next()           // 有 Token，放行
  } else {
    next('/login')   // 无 Token，跳转登录
  }
})

export default router
