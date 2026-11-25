/**
 * 应用入口文件
 * - 引入 Element Plus UI 组件库
 * - 引入 Vue Router 路由
 * - 引入 Pinia 状态管理
 * - 注册 Element Plus 图标
 */
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'          // 路由配置
import { createPinia } from 'pinia'     // Pinia 状态管理
import ElementPlus from 'element-plus'  // Element Plus 组件库
import 'element-plus/dist/index.css'    // Element Plus 样式
import * as ElementPlusIconsVue from '@element-plus/icons-vue'  // 图标库
import './style.css'                    // 全局自定义样式

// 创建 Vue 应用实例
const app = createApp(App)

// 全局注册所有 Element Plus 图标组件
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 挂载插件
app.use(createPinia())    // 状态管理
app.use(router)           // 路由
app.use(ElementPlus)      // UI 组件库

// 挂载应用到 DOM
app.mount('#app')
