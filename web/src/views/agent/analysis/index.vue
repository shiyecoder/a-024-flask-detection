<!--
  AI 智能分析页面
  功能：任务分析/性能分析/风险预警，支持选择任务与分析参数，展示AI分析结果
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="analysis-page">
    <el-row :gutter="16">
      <!-- ========== 左侧：分析结果展示区域（span=16） ========== -->
      <el-col :span="16">
        <el-card class="result-card" shadow="hover">
          <!-- 顶部分析类型选择 Tab -->
          <el-tabs v-model="activeTab" class="analysis-tabs" @tab-change="handleTabChange">
            <el-tab-pane label="任务分析" name="task">
              <template #label>
                <span class="tab-label">
                  <el-icon><DataAnalysis /></el-icon>
                  <span>任务分析</span>
                </span>
              </template>
            </el-tab-pane>
            <el-tab-pane label="性能分析" name="performance">
              <template #label>
                <span class="tab-label">
                  <el-icon><TrendCharts /></el-icon>
                  <span>性能分析</span>
                </span>
              </template>
            </el-tab-pane>
            <el-tab-pane label="风险预警" name="risk">
              <template #label>
                <span class="tab-label">
                  <el-icon><WarningFilled /></el-icon>
                  <span>风险预警</span>
                </span>
              </template>
            </el-tab-pane>
          </el-tabs>

          <!-- 分析结果内容区域 -->
          <div class="result-content" v-loading="analyzeLoading" element-loading-text="AI 分析中，请稍候...">
            <!-- 有分析结果时展示 -->
            <div v-if="analysisResult" class="result-sections">
              <!-- 分析结果元信息 -->
              <div class="result-meta">
                <el-tag type="info" size="small">{{ getTabLabel(activeTab) }}</el-tag>
                <span class="result-time">分析时间：{{ formatTime(analysisResultTime) }}</span>
              </div>
              <el-divider />
              <!-- 使用 Markdown 风格卡片展示 AI 返回文本 -->
              <div
                v-for="(section, index) in parsedSections"
                :key="index"
                class="analysis-section-card"
              >
                <h4 class="section-title">{{ section.title }}</h4>
                <div class="section-body" v-html="section.content"></div>
              </div>
              <!-- 原始文本备用展示 -->
              <div v-if="analysisResult && !parsedSections.length" class="raw-content">
                <pre>{{ analysisResult }}</pre>
              </div>
            </div>
            <!-- 无分析结果时展示空状态 -->
            <el-empty
              v-else
              description="请在右侧选择任务并设置参数，点击“开始分析”后查看结果"
              :image-size="160"
            />
          </div>
        </el-card>
      </el-col>

      <!-- ========== 右侧：操作面板（span=8） ========== -->
      <el-col :span="8">
        <!-- 分析参数设置卡片 -->
        <el-card class="panel-card" shadow="hover">
          <template #header>
            <div class="panel-header">
              <el-icon :size="18" color="#00bcd4"><Setting /></el-icon>
              <span>分析设置</span>
            </div>
          </template>

          <el-form label-position="top" class="panel-form">
            <!-- 选择任务（下拉列表） -->
            <el-form-item label="选择任务">
              <el-select
                v-model="analyzeParams.taskId"
                placeholder="请选择要分析的任务"
                filterable
                style="width: 100%; min-width: 200px"
                :loading="taskListLoading"
              >
                <el-option
                  v-for="task in taskList"
                  :key="task.id"
                  :label="task.taskName"
                  :value="task.id"
                />
              </el-select>
            </el-form-item>

            <!-- 分析深度选择 -->
            <el-form-item label="分析深度">
              <el-radio-group v-model="analyzeParams.depth" class="depth-radio-group">
                <el-radio-button value="quick">快速</el-radio-button>
                <el-radio-button value="standard">标准</el-radio-button>
                <el-radio-button value="deep">深度</el-radio-button>
              </el-radio-group>
            </el-form-item>

            <!-- 分析维度多选 -->
            <el-form-item label="分析维度">
              <el-checkbox-group v-model="analyzeParams.dimensions" class="dimension-checkbox-group">
                <el-checkbox value="performance" label="性能" />
                <el-checkbox value="security" label="安全" />
                <el-checkbox value="efficiency" label="效率" />
                <el-checkbox value="resource" label="资源" />
              </el-checkbox-group>
            </el-form-item>

            <!-- 开始分析按钮 -->
            <el-form-item>
              <el-button
                type="primary"
                class="analyze-btn"
                :loading="analyzeLoading"
                :disabled="!analyzeParams.taskId"
                @click="handleAnalyze"
              >
                <el-icon v-if="!analyzeLoading"><MagicStick /></el-icon>
                <span>{{ analyzeLoading ? '分析中...' : '开始分析' }}</span>
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- 分析历史列表卡片 -->
        <el-card class="panel-card history-card" shadow="hover">
          <template #header>
            <div class="panel-header">
              <el-icon :size="18" color="#00bcd4"><Clock /></el-icon>
              <span>分析历史</span>
            </div>
          </template>

          <!-- 历史记录列表（最近5条） -->
          <div v-if="historyList.length" class="history-list">
            <div
              v-for="(item, index) in historyList"
              :key="index"
              class="history-item"
              :class="{ active: activeHistoryIndex === index }"
              @click="handleHistoryClick(item, index)"
            >
              <div class="history-item-header">
                <el-tag size="small" :type="getTabTagType(item.tab)">
                  {{ getTabLabel(item.tab) }}
                </el-tag>
                <span class="history-time">{{ formatTime(item.time, 'MM-DD HH:mm') }}</span>
              </div>
              <div class="history-item-task">{{ item.taskName }}</div>
              <div class="history-item-params">
                <el-tag size="small" type="info" effect="plain">{{ getDepthLabel(item.depth) }}</el-tag>
                <span class="history-dimensions">
                  {{ item.dimensions.map(d => getDimensionLabel(d)).join('、') }}
                </span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无分析历史" :image-size="80" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
/**
 * AI 智能分析页面逻辑
 * 包含任务分析 / 性能分析 / 风险预警三个 Tab
 * 支持选择任务、设置分析参数、发起AI分析、查看历史记录
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  DataAnalysis, TrendCharts, WarningFilled,
  Setting, Clock, MagicStick
} from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== Tab 相关 ====================

/** 当前激活的分析类型 Tab */
const activeTab = ref('task')

/**
 * 获取 Tab 中文标签
 * @param {string} tab - Tab 名称
 * @returns {string} 中文标签
 */
const getTabLabel = (tab) => {
  const map = { task: '任务分析', performance: '性能分析', risk: '风险预警' }
  return map[tab] || tab
}

/**
 * 获取 Tab 对应 tag 类型
 * @param {string} tab - Tab 名称
 * @returns {string} tag 类型
 */
const getTabTagType = (tab) => {
  const map = { task: '', performance: 'success', risk: 'danger' }
  return map[tab] || 'info'
}

/** Tab 切换时的处理 */
const handleTabChange = () => {
  // Tab 切换时可根据需要处理，例如清空当前结果或保留
}

// ==================== 任务列表（下拉选择） ====================

/** 任务列表数据 */
const taskList = ref([])
/** 任务列表加载状态 */
const taskListLoading = ref(false)

/**
 * 获取任务列表（用于下拉选择）
 * 调用 GET /api/task/list 获取全部任务
 */
const fetchTaskList = async () => {
  taskListLoading.value = true
  try {
    const res = await request.get('/agent/task/list', { params: { page: 1, pageSize: 999 } })
    taskList.value = res.data?.list || []
  } catch (error) {
    console.error('获取任务列表失败：', error)
  } finally {
    taskListLoading.value = false
  }
}

// ==================== 分析参数 ====================

/** 分析参数 */
const analyzeParams = reactive({
  taskId: undefined,       // 选中的任务ID
  depth: 'standard',       // 分析深度：quick / standard / deep
  dimensions: ['performance', 'security']  // 分析维度（默认选中性能和安全）
})

/**
 * 获取分析深度中文标签
 * @param {string} depth - 深度值
 * @returns {string} 中文标签
 */
const getDepthLabel = (depth) => {
  const map = { quick: '快速', standard: '标准', deep: '深度' }
  return map[depth] || depth
}

/**
 * 获取分析维度中文标签
 * @param {string} dimension - 维度值
 * @returns {string} 中文标签
 */
const getDimensionLabel = (dimension) => {
  const map = { performance: '性能', security: '安全', efficiency: '效率', resource: '资源' }
  return map[dimension] || dimension
}

// ==================== 分析结果 ====================

/** 分析加载状态 */
const analyzeLoading = ref(false)
/** 分析结果原始文本 */
const analysisResult = ref('')
/** 分析结果时间 */
const analysisResultTime = ref('')

/**
 * 将 AI 返回文本解析为分段卡片数据
 * 识别 Markdown 标题格式（如 ## 标题），分割为多个区块
 */
const parsedSections = computed(() => {
  if (!analysisResult.value) return []
  const lines = analysisResult.value.split('\n')
  const sections = []
  let currentSection = null

  lines.forEach(line => {
    const trimmed = line.trim()
    if (!trimmed) return
    // 识别 Markdown 标题行
    const headingMatch = trimmed.match(/^#{1,4}\s+(.+)/)
    if (headingMatch) {
      if (currentSection) sections.push(currentSection)
      currentSection = { title: headingMatch[1], content: '' }
    } else {
      if (!currentSection) {
        currentSection = { title: getTabLabel(activeTab.value), content: '' }
      }
      // 将普通文本行转为 HTML 段落（支持 Markdown 列表用 • 代替）
      let formattedLine = trimmed
      // 将 Markdown 列表标记转为圆点符号
      formattedLine = formattedLine.replace(/^[-*]\s+/, '• ')
      currentSection.content += (currentSection.content ? '<br>' : '') + formattedLine
    }
  })
  if (currentSection) sections.push(currentSection)
  return sections
})

const streamAnalyze = async (taskId, payload, onChunk) => {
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
        throw new Error(payload.message || 'AI流式分析失败')
      }
    }
  }

  return finalResult
}

/**
 * 发起 AI 分析请求
 * 调用 POST /api/task/ai-analyze 触发分析
 */
const handleAnalyze = async () => {
  // 参数校验
  if (!analyzeParams.taskId) {
    ElMessage.warning('请先选择要分析的任务')
    return
  }
  if (!analyzeParams.dimensions.length) {
    ElMessage.warning('请至少选择一个分析维度')
    return
  }

  analyzeLoading.value = true
  analysisResult.value = ''
  try {
    const streamPayload = {
      taskId: analyzeParams.taskId,
      depth: analyzeParams.depth,
      dimensions: analyzeParams.dimensions,
      type: activeTab.value  // 传入当前分析类型
    }

    const streamedResult = await streamAnalyze(analyzeParams.taskId, streamPayload, (chunk) => {
      analysisResult.value += chunk
    })

    if (streamedResult) {
      analysisResult.value = streamedResult
    }
    analysisResultTime.value = new Date().toISOString()

    // 获取任务名称（用于历史记录）
    const selectedTask = taskList.value.find(t => t.id === analyzeParams.taskId)
    const taskName = selectedTask ? selectedTask.taskName : `任务#${analyzeParams.taskId}`

    // 添加到分析历史（只保留最近5条）
    addHistory({
      tab: activeTab.value,
      taskName,
      taskId: analyzeParams.taskId,
      depth: analyzeParams.depth,
      dimensions: [...analyzeParams.dimensions],
      time: analysisResultTime.value,
      result: analysisResult.value
    })

    ElMessage.success('分析完成')
  } catch (error) {
    console.error('AI分析请求失败：', error)
    ElMessage.error('分析失败，请稍后重试')
  } finally {
    analyzeLoading.value = false
  }
}

// ==================== 分析历史 ====================

/** 分析历史列表（最多保留5条） */
const historyList = ref([])
/** 当前激活的历史记录索引 */
const activeHistoryIndex = ref(-1)

/**
 * 添加分析记录到历史
 * @param {Object} record - 分析记录
 */
const addHistory = (record) => {
  // 在头部插入最新记录
  historyList.value.unshift(record)
  // 只保留最近5条
  if (historyList.value.length > 5) {
    historyList.value = historyList.value.slice(0, 5)
  }
  // 激活最新记录
  activeHistoryIndex.value = 0
}

/**
 * 点击历史记录回显结果
 * @param {Object} item - 历史记录项
 * @param {number} index - 记录索引
 */
const handleHistoryClick = (item, index) => {
  activeHistoryIndex.value = index
  // 回显分析结果
  activeTab.value = item.tab
  analysisResult.value = item.result
  analysisResultTime.value = item.time
  // 回显分析参数
  analyzeParams.taskId = item.taskId
  analyzeParams.depth = item.depth
  analyzeParams.dimensions = [...item.dimensions]
}

// ==================== 生命周期 ====================

/** 页面挂载时加载任务列表 */
onMounted(() => {
  fetchTaskList()
})
</script>

<style scoped>
/* ========== 页面容器 ========== */
.analysis-page {
  padding: 20px;
  background: #f0f2f5;
  min-height: 100%;
}

/* ========== 左侧结果卡片 ========== */
.result-card {
  border-radius: 8px;
  min-height: calc(100vh - 140px);
}

.result-card :deep(.el-card__body) {
  padding: 0;
}

/* ========== Tab 样式 ========== */
.analysis-tabs {
  padding: 0 20px;
}

.analysis-tabs :deep(.el-tabs__item.is-active) {
  color: #00bcd4;
}

.analysis-tabs :deep(.el-tabs__active-bar) {
  background-color: #00bcd4;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

/* ========== 分析结果内容区域 ========== */
.result-content {
  padding: 20px;
  min-height: 400px;
}

/* 结果元信息 */
.result-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-time {
  font-size: 13px;
  color: #999;
}

/* ========== 分析结果分段卡片 ========== */
.analysis-section-card {
  background: #f8fafc;
  border-left: 3px solid #00bcd4;
  border-radius: 4px;
  padding: 16px 20px;
  margin-bottom: 12px;
  transition: box-shadow 0.2s;
}

.analysis-section-card:hover {
  box-shadow: 0 2px 8px rgba(0, 188, 212, 0.12);
}

.section-title {
  margin: 0 0 10px 0;
  font-size: 15px;
  font-weight: 600;
  color: #0d2137;
}

.section-body {
  margin: 0;
  font-size: 14px;
  color: #555;
  line-height: 1.8;
}

/* 原始文本备用样式 */
.raw-content pre {
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 14px;
  color: #333;
  background: #f5f5f5;
  padding: 16px;
  border-radius: 8px;
  line-height: 1.8;
}

/* ========== 右侧操作面板卡片 ========== */
.panel-card {
  border-radius: 8px;
  margin-bottom: 16px;
}

.panel-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  color: #0d2137;
}

/* ========== 面板表单 ========== */
.panel-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: #333;
}

/* 分析深度单选按钮组 */
.depth-radio-group {
  width: 100%;
}

.depth-radio-group :deep(.el-radio-button__inner) {
  width: 100%;
}

.depth-radio-group :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
  background-color: #00bcd4;
  border-color: #00bcd4;
}

/* 分析维度复选框组 */
.dimension-checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.dimension-checkbox-group :deep(.el-checkbox) {
  margin-right: 0;
}

/* 开始分析按钮 */
.analyze-btn {
  width: 100%;
  height: 42px;
  font-size: 15px;
  background: linear-gradient(135deg, #0d2137, #00bcd4);
  border: none;
  border-radius: 8px;
  letter-spacing: 2px;
}

.analyze-btn:hover {
  background: linear-gradient(135deg, #142d47, #26c6da);
}

.analyze-btn:disabled {
  background: #c0c4cc;
  cursor: not-allowed;
}

/* ========== 分析历史卡片 ========== */
.history-card :deep(.el-card__body) {
  padding: 12px 16px;
}

.history-list {
  max-height: 400px;
  overflow-y: auto;
}

/* 历史记录项 */
.history-item {
  padding: 12px;
  border-radius: 6px;
  cursor: pointer;
  border: 1px solid #eee;
  margin-bottom: 8px;
  transition: all 0.2s;
}

.history-item:hover {
  border-color: #00bcd4;
  background: #f8fcfd;
}

.history-item.active {
  border-color: #00bcd4;
  background: linear-gradient(135deg, rgba(13, 33, 55, 0.03), rgba(0, 188, 212, 0.06));
}

.history-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.history-time {
  font-size: 12px;
  color: #aaa;
}

.history-item-task {
  font-size: 14px;
  font-weight: 500;
  color: #0d2137;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-item-params {
  display: flex;
  align-items: center;
  gap: 8px;
}

.history-dimensions {
  font-size: 12px;
  color: #999;
}
</style>
