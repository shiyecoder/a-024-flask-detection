<!--
  任务调度页面
  功能：调度概览卡片、任务调度列表、调度日志时间线、智能调度分析
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="schedule-management">
    <!-- ========== 调度概览卡片区域 ========== -->
    <el-row :gutter="16" class="overview-row">
      <!-- 总任务数 -->
      <el-col :span="6">
        <el-card class="overview-card" shadow="hover">
          <div class="overview-content">
            <div class="overview-icon" style="background: #0d2137;">
              <el-icon :size="28"><List /></el-icon>
            </div>
            <div class="overview-info">
              <div class="overview-value">{{ overviewData.totalCount }}</div>
              <div class="overview-label">总任务数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <!-- 待调度 -->
      <el-col :span="6">
        <el-card class="overview-card" shadow="hover">
          <div class="overview-content">
            <div class="overview-icon" style="background: #e6a23c;">
              <el-icon :size="28"><Clock /></el-icon>
            </div>
            <div class="overview-info">
              <div class="overview-value">{{ overviewData.pendingCount }}</div>
              <div class="overview-label">待调度</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <!-- 运行中 -->
      <el-col :span="6">
        <el-card class="overview-card" shadow="hover">
          <div class="overview-content">
            <div class="overview-icon" style="background: #00bcd4;">
              <el-icon :size="28"><Loading /></el-icon>
            </div>
            <div class="overview-info">
              <div class="overview-value">{{ overviewData.runningCount }}</div>
              <div class="overview-label">运行中</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <!-- 已完成 -->
      <el-col :span="6">
        <el-card class="overview-card" shadow="hover">
          <div class="overview-content">
            <div class="overview-icon" style="background: #67c23a;">
              <el-icon :size="28"><CircleCheck /></el-icon>
            </div>
            <div class="overview-info">
              <div class="overview-value">{{ overviewData.completedCount }}</div>
              <div class="overview-label">已完成</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- ========== 搜索条件区域 ========== -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 任务名称搜索 -->
        <el-form-item label="任务名称">
          <el-input
            v-model="queryParams.taskName"
            placeholder="请输入任务名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 调度状态下拉筛选 -->
        <el-form-item label="状态">
          <el-select
            v-model="queryParams.status"
            placeholder="全部"
            clearable
            style="min-width: 200px"
          >
            <el-option
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <!-- 搜索、重置、智能调度按钮 -->
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
          <el-button
            type="warning"
            :icon="MagicStick"
            :loading="aiScheduleLoading"
            @click="handleAiSchedule"
          >智能调度</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- ========== 调度列表表格区域 ========== -->
    <el-card class="table-card" shadow="hover">
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <!-- 任务名称 -->
        <el-table-column prop="taskName" label="任务名称" show-overflow-tooltip />
        <!-- 调度状态：使用 tag 展示 -->
        <el-table-column label="调度状态" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 优先级：不同颜色 tag -->
        <el-table-column label="优先级" align="center">
          <template #default="{ row }">
            <el-tag :color="getPriorityColor(row.priority)" effect="dark" style="border: none;">
              {{ getPriorityLabel(row.priority) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- Agent 分配数 -->
        <el-table-column prop="agentCount" label="Agent分配数" align="center" />
        <!-- 开始时间 -->
        <el-table-column label="开始时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.startTime) }}
          </template>
        </el-table-column>
        <!-- 结束时间 -->
        <el-table-column label="结束时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.endTime) }}
          </template>
        </el-table-column>
        <!-- 耗时 -->
        <el-table-column label="耗时" align="center">
          <template #default="{ row }">
            {{ calcDuration(row.startTime, row.endTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link :icon="View" @click="handleViewLog(row)">调度日志</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- ========== 调度日志弹窗（时间线组件） ========== -->
    <el-dialog
      v-model="logDialogVisible"
      title="调度日志"
      width="650px"
      destroy-on-close
    >
      <!-- 任务基本信息 -->
      <el-descriptions :column="2" border class="log-desc">
        <el-descriptions-item label="任务名称">{{ currentTask.taskName }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ getStatusLabel(currentTask.status) }}</el-descriptions-item>
      </el-descriptions>

      <!-- 调度日志时间线 -->
      <div class="log-timeline" v-if="scheduleLogs.length">
        <el-timeline>
          <el-timeline-item
            v-for="(log, index) in scheduleLogs"
            :key="index"
            :timestamp="formatTime(log.time)"
            :color="getLogColor(log.level)"
            placement="top"
          >
            <div class="log-item">
              <el-tag :type="getLogTagType(log.level)" size="small" style="margin-right: 8px;">
                {{ log.level }}
              </el-tag>
              <span>{{ log.message }}</span>
            </div>
          </el-timeline-item>
        </el-timeline>
      </div>
      <el-empty v-else description="暂无调度日志" />
    </el-dialog>

    <!-- ========== 智能调度建议弹窗 ========== -->
    <el-dialog
      v-model="aiDialogVisible"
      title="AI 智能调度建议"
      width="700px"
      destroy-on-close
    >
      <div class="ai-result">
        <!-- AI 建议内容展示 -->
        <div class="ai-suggestion-header">
          <el-icon :size="22" color="#00bcd4"><MagicStick /></el-icon>
          <span class="ai-suggestion-title">AI 调度分析结果</span>
        </div>
        <el-divider />
        <!-- AI 返回内容以 Markdown 风格卡片展示 -->
        <div class="ai-content" v-if="aiSuggestion">
          <div
            v-for="(section, index) in aiSuggestionSections"
            :key="index"
            class="ai-section-card"
          >
            <h4 class="ai-section-title">{{ section.title }}</h4>
            <p class="ai-section-body" v-html="section.content"></p>
          </div>
        </div>
        <!-- 原始文本备用展示 -->
        <div v-if="aiSuggestion && !aiSuggestionSections.length" class="ai-raw-content">
          <pre>{{ aiSuggestion }}</pre>
        </div>
        <el-empty v-if="!aiSuggestion" description="暂无调度建议" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 任务调度页面逻辑
 * 包含调度概览统计、任务列表、调度日志查看、AI智能调度分析
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Search, Refresh, View, MagicStick,
  List, Clock, Loading, CircleCheck
} from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 选项常量定义 ====================

/** 调度状态选项列表 */
const statusOptions = [
  { label: '待执行', value: 'pending' },
  { label: '执行中', value: 'running' },
  { label: '已完成', value: 'completed' },
  { label: '已失败', value: 'failed' },
  { label: '已取消', value: 'cancelled' }
]

// ==================== 概览数据 ====================

/** 调度概览统计数据 */
const overviewData = reactive({
  totalCount: 0,
  pendingCount: 0,
  runningCount: 0,
  completedCount: 0
})

/**
 * 根据列表数据计算概览统计
 * @param {Array} list - 全量任务列表
 */
const calcOverview = (list) => {
  overviewData.totalCount = list.length
  overviewData.pendingCount = list.filter(item => item.status === 'pending').length
  overviewData.runningCount = list.filter(item => item.status === 'running').length
  overviewData.completedCount = list.filter(item => item.status === 'completed').length
}

// ==================== 列表相关 ====================

/** 表格数据 */
const tableData = ref([])
/** 数据总量（分页用） */
const total = ref(0)
/** 列表加载状态 */
const loading = ref(false)

/** 查询参数（包含分页与筛选条件） */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  taskName: '',
  status: undefined
})

/**
 * 获取任务调度列表
 * 复用 GET /api/task/list 接口数据
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/agent/task/list', { params: queryParams })
    const list = (res.data?.list || []).map((item) => ({
      ...item,
      agentCount: item.agentCount || item.totalSteps || 1,
      priority: item.priority >= 7 ? 'high' : item.priority >= 4 ? 'medium' : (item.priority ? 'low' : item.priority)
    }))
    tableData.value = list
    total.value = res.data?.total || 0
    // 同时更新概览数据（基于全量数据或当前页数据）
    calcOverview(list)
  } catch (error) {
    console.error('获取调度列表失败：', error)
  } finally {
    loading.value = false
  }
}

/** 搜索按钮点击：重置页码后重新查询 */
const handleSearch = () => {
  queryParams.page = 1
  fetchList()
}

/** 重置搜索条件并刷新列表 */
const handleReset = () => {
  queryParams.taskName = ''
  queryParams.status = undefined
  queryParams.page = 1
  fetchList()
}

// ==================== 工具方法 ====================

/**
 * 获取状态中文文本
 * @param {string} status - 状态值
 * @returns {string} 状态中文名称
 */
const getStatusLabel = (status) => {
  const map = { pending: '待执行', running: '执行中', completed: '已完成', failed: '已失败', cancelled: '已取消' }
  return map[status] || status || '--'
}

/**
 * 获取状态对应的 tag 类型
 * @param {string} status - 状态值
 * @returns {string} Element Plus tag type
 */
const getStatusTag = (status) => {
  const map = { pending: 'info', running: '', completed: 'success', failed: 'danger', cancelled: 'warning' }
  return map[status] || 'info'
}

/**
 * 获取优先级中文文本
 * @param {string} priority - 优先级值
 * @returns {string} 优先级中文名称
 */
const getPriorityLabel = (priority) => {
  const map = { high: '高', medium: '中', low: '低', 9: '高', 8: '高', 7: '高', 6: '中', 5: '中', 4: '中', 3: '低', 2: '低', 1: '低' }
  return map[priority] || priority || '--'
}

/**
 * 获取优先级对应颜色
 * @param {string} priority - 优先级值
 * @returns {string} 颜色值
 */
const getPriorityColor = (priority) => {
  const map = { high: '#f56c6c', medium: '#e6a23c', low: '#67c23a', 9: '#f56c6c', 8: '#f56c6c', 7: '#f56c6c', 6: '#e6a23c', 5: '#e6a23c', 4: '#e6a23c', 3: '#67c23a', 2: '#67c23a', 1: '#67c23a' }
  return map[priority] || '#909399'
}

/**
 * 计算耗时（从开始到结束的时间差）
 * @param {string} startTime - 开始时间
 * @param {string} endTime - 结束时间
 * @returns {string} 耗时文本
 */
const calcDuration = (startTime, endTime) => {
  if (!startTime) return '--'
  const start = new Date(startTime).getTime()
  const end = endTime ? new Date(endTime).getTime() : Date.now()
  const diff = Math.max(0, end - start)
  const seconds = Math.floor(diff / 1000)
  // 格式化为 时:分:秒
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  if (h > 0) return `${h}时${m}分${s}秒`
  if (m > 0) return `${m}分${s}秒`
  return `${s}秒`
}

// ==================== 调度日志相关 ====================

/** 日志弹窗可见性 */
const logDialogVisible = ref(false)
/** 当前查看日志的任务 */
const currentTask = ref({})
/** 调度日志列表 */
const scheduleLogs = ref([])

/**
 * 查看调度日志
 * 调用 GET /api/task/detail/:id 获取包含日志的任务详情
 * @param {Object} row - 当前行数据
 */
const handleViewLog = async (row) => {
  currentTask.value = row
  try {
    const res = await request.get(`/agent/task/${row.id}`)
    // 从详情中提取调度日志
    const steps = res.data?.steps || []
    if (steps.length) {
      scheduleLogs.value = steps.map((s) => ({
        time: s.updateTime || s.createTime,
        level: s.status === 'success' ? 'SUCCESS' : s.status === 'failed' ? 'ERROR' : (s.status === 'running' ? 'INFO' : 'WARN'),
        message: `${s.stepName || '步骤'}：${s.outputData || s.inputData || '--'}`
      }))
    } else {
      scheduleLogs.value = [{
        time: res.data?.updateTime || res.data?.endTime || res.data?.startTime || row.updateTime || row.endTime || row.startTime || new Date().toISOString(),
        level: row.status === 'failed' ? 'ERROR' : (row.status === 'completed' ? 'SUCCESS' : 'INFO'),
        message: res.data?.result || res.data?.description || '暂无步骤日志，显示任务状态摘要'
      }]
    }
    logDialogVisible.value = true
  } catch (error) {
    console.error('获取调度日志失败：', error)
  }
}

/**
 * 获取日志级别对应的时间线颜色
 * @param {string} level - 日志级别
 * @returns {string} 颜色值
 */
const getLogColor = (level) => {
  const map = { INFO: '#00bcd4', WARN: '#e6a23c', ERROR: '#f56c6c', SUCCESS: '#67c23a' }
  return map[level] || '#909399'
}

/**
 * 获取日志级别对应的 tag 类型
 * @param {string} level - 日志级别
 * @returns {string} tag 类型
 */
const getLogTagType = (level) => {
  const map = { INFO: '', WARN: 'warning', ERROR: 'danger', SUCCESS: 'success' }
  return map[level] || 'info'
}

// ==================== AI 智能调度 ====================

/** 智能调度加载状态 */
const aiScheduleLoading = ref(false)
/** AI 建议弹窗可见性 */
const aiDialogVisible = ref(false)
/** AI 返回的调度建议原始文本 */
const aiSuggestion = ref('')

/**
 * 将 AI 返回文本解析为分段卡片数据
 * 按换行分段，识别 Markdown 标题格式
 */
const aiSuggestionSections = computed(() => {
  if (!aiSuggestion.value) return []
  const lines = aiSuggestion.value.split('\n')
  const sections = []
  let currentSection = null

  lines.forEach(line => {
    const trimmed = line.trim()
    if (!trimmed) return
    // 识别 Markdown 标题行（如 ## 标题）
    const headingMatch = trimmed.match(/^#{1,4}\s+(.+)/)
    if (headingMatch) {
      if (currentSection) sections.push(currentSection)
      currentSection = { title: headingMatch[1], content: '' }
    } else {
      if (!currentSection) {
        currentSection = { title: '调度建议', content: '' }
      }
      // 累积内容，使用 <br> 换行
      currentSection.content += (currentSection.content ? '<br>' : '') + trimmed
    }
  })
  if (currentSection) sections.push(currentSection)
  return sections
})

const streamAiSuggestion = async (taskId, payload, onChunk) => {
  const token = localStorage.getItem('token') || ''
  const response = await fetch(`/api/agent/task/analysis/stream/${taskId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify(payload)
  })

  if (!response.ok || !response.body) {
    throw new Error('流式接口调用失败')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''
  let finalResult = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const events = buffer.split('\n\n')
    buffer = events.pop() || ''

    for (const rawEvent of events) {
      const dataLine = rawEvent.split('\n').find((line) => line.startsWith('data: '))
      if (!dataLine) continue
      const payload = JSON.parse(dataLine.slice(6))
      if (payload.type === 'chunk') {
        onChunk(payload.content || '')
      } else if (payload.type === 'done') {
        finalResult = payload.result || finalResult
      } else if (payload.type === 'error') {
        throw new Error(payload.message || 'AI流式调度失败')
      }
    }
  }

  return finalResult
}

/**
 * 触发 AI 智能调度分析
 * 调用 POST /api/task/ai-schedule 获取调度建议
 */
const handleAiSchedule = async () => {
  aiScheduleLoading.value = true
  try {
    const targetTaskId = tableData.value[0]?.id
    if (!targetTaskId) {
      ElMessage.warning('暂无可分析任务')
      aiScheduleLoading.value = false
      return
    }
    aiSuggestion.value = ''
    aiDialogVisible.value = true
    const streamPayload = { taskId: targetTaskId, type: 'schedule' }
    const streamResult = await streamAiSuggestion(targetTaskId, streamPayload, (chunk) => {
      aiSuggestion.value += chunk
    })
    if (streamResult) {
      aiSuggestion.value = streamResult
    }
  } catch (error) {
    console.error('AI智能调度分析失败：', error)
    ElMessage.error('智能调度分析失败，请稍后重试')
  } finally {
    aiScheduleLoading.value = false
  }
}

// ==================== 生命周期 ====================

/** 页面挂载时加载列表数据 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* ========== 页面容器 ========== */
.schedule-management {
  padding: 20px;
  background: #f0f2f5;
  min-height: 100%;
}

/* ========== 概览卡片区域 ========== */
.overview-row {
  margin-bottom: 16px;
}

.overview-card {
  border-radius: 8px;
  cursor: default;
}

.overview-card :deep(.el-card__body) {
  padding: 20px;
}

.overview-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

/* 概览图标容器 */
.overview-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
  flex-shrink: 0;
}

/* 概览数值与标签 */
.overview-info {
  flex: 1;
}

.overview-value {
  font-size: 28px;
  font-weight: 700;
  color: #0d2137;
  line-height: 1.2;
}

.overview-label {
  font-size: 14px;
  color: #8c8c8c;
  margin-top: 4px;
}

/* ========== 搜索卡片 ========== */
.search-card {
  margin-bottom: 16px;
  border-radius: 8px;
}

.search-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

.search-form .el-form-item {
  margin-bottom: 16px;
}

/* ========== 表格卡片 ========== */
.table-card {
  border-radius: 8px;
}

/* ========== 表格表头深蓝主题样式 ========== */
.table-card :deep(.el-table th) {
  background-color: #0d2137;
  color: #ffffff;
  font-weight: 600;
}

/* ========== 分页容器 ========== */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
  padding: 8px 0;
}

/* ========== 分页组件青色主题 ========== */
.pagination-wrapper :deep(.el-pagination.is-background .el-pager li.is-active) {
  background-color: #00bcd4;
}

/* ========== 日志弹窗描述区 ========== */
.log-desc {
  margin-bottom: 20px;
}

/* ========== 日志时间线 ========== */
.log-timeline {
  max-height: 400px;
  overflow-y: auto;
  padding: 10px 0;
}

.log-item {
  display: flex;
  align-items: center;
  font-size: 14px;
  color: #333;
}

/* ========== AI 建议弹窗 ========== */
.ai-result {
  min-height: 200px;
}

.ai-suggestion-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ai-suggestion-title {
  font-size: 16px;
  font-weight: 600;
  color: #0d2137;
}

/* AI 分段卡片 */
.ai-section-card {
  background: #f8fafc;
  border-left: 3px solid #00bcd4;
  border-radius: 4px;
  padding: 16px;
  margin-bottom: 12px;
}

.ai-section-title {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 600;
  color: #0d2137;
}

.ai-section-body {
  margin: 0;
  font-size: 14px;
  color: #555;
  line-height: 1.8;
}

/* AI 原始文本展示 */
.ai-raw-content pre {
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 14px;
  color: #333;
  background: #f5f5f5;
  padding: 16px;
  border-radius: 8px;
  line-height: 1.8;
}

/* ========== 智能调度按钮颜色 ========== */
.search-form :deep(.el-button--warning) {
  background: linear-gradient(135deg, #0d2137, #00bcd4);
  border-color: #00bcd4;
  color: #ffffff;
}

.search-form :deep(.el-button--warning:hover) {
  background: linear-gradient(135deg, #142d47, #26c6da);
  border-color: #26c6da;
}
</style>
