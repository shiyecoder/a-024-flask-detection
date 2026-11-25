<template>
  <!-- 并发监控页面 -->
  <div class="monitor-container">
    <!-- 实时监控卡片区域，每10秒自动刷新 -->
    <el-row :gutter="16" class="monitor-cards">
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-title">当前并发数</div>
          <div class="stat-value">{{ realtimeData.currentConcurrency || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-title">活跃线程</div>
          <div class="stat-value">{{ realtimeData.activeThreads || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-title">等待队列长度</div>
          <div class="stat-value">{{ realtimeData.waitQueueLength || 0 }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-title">锁冲突次数</div>
          <div class="stat-value">{{ realtimeData.lockConflicts || 0 }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline>
        <!-- 资源名称搜索 -->
        <el-form-item label="资源名称">
          <el-input
            v-model="queryParams.resourceName"
            placeholder="请输入资源名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 监控状态下拉筛选 -->
        <el-form-item label="监控状态">
          <el-select
            v-model="queryParams.status"
            placeholder="请选择监控状态"
            clearable
            style="min-width: 200px"
          >
            <el-option label="正常" value="正常" />
            <el-option label="告警" value="告警" />
            <el-option label="危险" value="危险" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>搜索
          </el-button>
          <el-button @click="resetQuery">
            <el-icon><Refresh /></el-icon>重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 监控列表表格 -->
    <el-card class="table-card" shadow="hover">
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="resourceName" label="资源名称" show-overflow-tooltip />
        <el-table-column prop="resourceType" label="资源类型" />
        <!-- 并发使用率，使用el-progress组件展示 -->
        <el-table-column label="并发使用率">
          <template #default="{ row }">
            <el-progress
              :percentage="calcUsageRate(row.currentConcurrency, row.maxConcurrency)"
              :color="getProgressColor(calcUsageRate(row.currentConcurrency, row.maxConcurrency))"
              :stroke-width="16"
              :text-inside="true"
            />
          </template>
        </el-table-column>
        <el-table-column prop="currentConcurrency" label="当前并发数" />
        <el-table-column prop="maxConcurrency" label="最大并发数" />
        <el-table-column prop="waitQueue" label="等待队列" />
        <el-table-column prop="lockConflicts" label="锁冲突数" />
        <el-table-column prop="avgWaitTime" label="平均等待时间(ms)" />
        <!-- 状态tag，正常绿色/告警橙色/危险红色 -->
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 更新时间格式化 -->
        <el-table-column prop="updateTime" label="更新时间">
          <template #default="{ row }">
            {{ formatTime(row.updateTime) }}
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件 -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="getList"
          @current-change="getList"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
/**
 * 并发监控页面
 * 功能：实时监控并发状态，支持搜索、分页
 * 每10秒自动刷新实时监控数据
 */
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import { formatTime } from '@/utils/time'
import request from '@/utils/request'

// ==================== 实时监控数据 ====================

/** 实时监控数据对象 */
const realtimeData = reactive({
  currentConcurrency: 0,
  activeThreads: 0,
  waitQueueLength: 0,
  lockConflicts: 0
})

/** 定时器引用 */
let realtimeTimer = null

/** 获取实时监控数据 */
const getRealtimeData = async () => {
  try {
    const res = await request.get('/concurrency/monitor/latest')
    const data = res.data || []
    if (Array.isArray(data) && data.length) {
      const last = data[data.length - 1]
      Object.assign(realtimeData, {
        currentConcurrency: last.activeTasks || 0,
        activeThreads: last.activeTasks || 0,
        waitQueueLength: last.waitingLocks || 0,
        lockConflicts: last.conflictCount || 0
      })
    }
  } catch (error) {
    console.error('获取实时监控数据失败:', error)
  }
}

/** 启动定时刷新（每10秒） */
const startRealtimeRefresh = () => {
  getRealtimeData()
  realtimeTimer = setInterval(getRealtimeData, 10000)
}

/** 停止定时刷新 */
const stopRealtimeRefresh = () => {
  if (realtimeTimer) {
    clearInterval(realtimeTimer)
    realtimeTimer = null
  }
}

// ==================== 搜索与列表相关 ====================

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  resourceName: '',
  status: ''
})

/** 列表数据 */
const tableData = ref([])
/** 数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 获取监控列表数据 */
const getList = async () => {
  loading.value = true
  try {
    const res = await request.get('/concurrency/monitor/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      resourceName: item.resourceName || `资源-${item.id}`,
      resourceType: item.resourceType || '共享资源',
      currentConcurrency: item.currentConcurrency || item.activeTasks || 0,
      maxConcurrency: item.maxConcurrency || 100,
      waitQueue: item.waitQueue || item.waitingLocks || 0,
      lockConflicts: item.lockConflicts || item.conflictCount || 0,
      avgWaitTime: item.avgWaitTime || item.avgLatency || 0,
      status: item.status || ((item.conflictCount || 0) > 15 ? '危险' : ((item.conflictCount || 0) > 8 ? '告警' : '正常')),
      updateTime: item.updateTime || item.timestamp
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取监控列表失败:', error)
  } finally {
    loading.value = false
  }
}

/** 搜索按钮点击 */
const handleSearch = () => {
  queryParams.page = 1
  getList()
}

/** 重置搜索条件 */
const resetQuery = () => {
  queryParams.resourceName = ''
  queryParams.status = ''
  queryParams.page = 1
  getList()
}

// ==================== 工具函数 ====================

/** 计算并发使用率百分比 */
const calcUsageRate = (current, max) => {
  if (!max || max === 0) return 0
  return Math.round((current / max) * 100)
}

/** 根据使用率获取进度条颜色 */
const getProgressColor = (percentage) => {
  if (percentage >= 90) return '#f56c6c'    // 危险：红色
  if (percentage >= 70) return '#e6a23c'    // 告警：橙色
  return '#00bcd4'                           // 正常：青色
}

/** 根据状态获取tag类型 */
const getStatusTag = (status) => {
  const map = {
    '正常': 'success',   // 绿色
    '告警': 'warning',   // 橙色
    '危险': 'danger'     // 红色
  }
  return map[status] || 'info'
}

// ==================== 生命周期 ====================

/** 页面加载时获取列表并启动实时刷新 */
onMounted(() => {
  getList()
  startRealtimeRefresh()
})

/** 页面卸载前停止定时刷新 */
onBeforeUnmount(() => {
  stopRealtimeRefresh()
})
</script>

<style scoped>
/* 页面容器 */
.monitor-container {
  padding: 20px;
}

/* 实时监控卡片区域 */
.monitor-cards {
  margin-bottom: 16px;
}

/* 统计卡片样式 */
.stat-card {
  background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 100%);
  color: #fff;
  text-align: center;
}
.stat-title {
  font-size: 14px;
  color: #b0bec5;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #00bcd4;
}

/* 搜索卡片 */
.search-card {
  margin-bottom: 16px;
  background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 100%);
}
.search-card :deep(.el-form-item__label) {
  color: #e0e0e0;
}
.search-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

/* 表格区域 */
.table-card {
  background: #fff;
}

/* 分页区域 */
.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 主色调按钮覆盖 */
:deep(.el-button--primary) {
  background-color: #00bcd4;
  border-color: #00bcd4;
}
:deep(.el-button--primary:hover) {
  background-color: #00acc1;
  border-color: #00acc1;
}
</style>
