<!--
  AI Agent 任务管理页面
  功能：任务的增删改查、执行、查看详情（含步骤列表）
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="task-management">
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
        <!-- 任务类型下拉筛选 -->
        <el-form-item label="任务类型">
          <el-select
            v-model="queryParams.taskType"
            placeholder="全部"
            clearable
            style="min-width: 200px"
          >
            <el-option
              v-for="item in taskTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <!-- 状态下拉筛选 -->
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
        <!-- 搜索与重置按钮 -->
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- ========== 操作按钮与数据表格区域 ========== -->
    <el-card class="table-card" shadow="hover">
      <!-- 顶部操作栏 -->
      <div class="table-toolbar">
        <el-button type="primary" :icon="Plus" @click="handleAdd">新增任务</el-button>
      </div>

      <!-- 任务列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <!-- 任务名称 -->
        <el-table-column prop="taskName" label="任务名称" show-overflow-tooltip />
        <!-- 任务类型：使用 tag 展示 -->
        <el-table-column label="任务类型" align="center">
          <template #default="{ row }">
            <el-tag :type="getTaskTypeTag(row.taskType)">
              {{ getTaskTypeLabel(row.taskType) }}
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
        <!-- 执行进度：使用 el-progress 组件 -->
        <el-table-column label="执行进度" align="center" min-width="150">
          <template #default="{ row }">
            <el-progress
              :percentage="row.progress || 0"
              :status="getProgressStatus(row.status)"
              :stroke-width="14"
              striped
              striped-flow
            />
          </template>
        </el-table-column>
        <!-- 状态 tag -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 创建人 -->
        <el-table-column prop="createBy" label="创建人" show-overflow-tooltip />
        <!-- 创建时间：使用 formatTime 格式化 -->
        <el-table-column label="创建时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center" min-width="260">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
            <el-button type="warning" link :icon="View" @click="handleDetail(row)">详情</el-button>
            <el-button
              type="success"
              link
              :icon="VideoPlay"
              :disabled="row.status === 'running'"
              @click="handleExecute(row)"
            >执行</el-button>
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

    <!-- ========== 新增/编辑任务弹窗 ========== -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="620px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <!-- 任务名称 -->
        <el-form-item label="任务名称" prop="taskName">
          <el-input v-model="formData.taskName" placeholder="请输入任务名称" />
        </el-form-item>
        <!-- 任务类型选择 -->
        <el-form-item label="任务类型" prop="taskType">
          <el-select
            v-model="formData.taskType"
            placeholder="请选择任务类型"
            style="width: 100%"
          >
            <el-option
              v-for="item in taskTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <!-- 优先级选择 -->
        <el-form-item label="优先级" prop="priority">
          <el-select
            v-model="formData.priority"
            placeholder="请选择优先级"
            style="width: 100%"
          >
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <!-- Agent 数量（数字输入） -->
        <el-form-item label="Agent数量" prop="agentCount">
          <el-input-number
            v-model="formData.agentCount"
            :min="1"
            :max="100"
            placeholder="请输入Agent数量"
            style="width: 100%"
          />
        </el-form-item>
        <!-- 超时时间（秒） -->
        <el-form-item label="超时时间" prop="timeout">
          <el-input-number
            v-model="formData.timeout"
            :min="10"
            :max="86400"
            placeholder="请输入超时时间（秒）"
            style="width: 100%"
          >
            <template #suffix>秒</template>
          </el-input-number>
        </el-form-item>
        <!-- 目标地址 -->
        <el-form-item label="目标地址" prop="targetUrl">
          <el-input v-model="formData.targetUrl" placeholder="请输入目标地址" />
        </el-form-item>
        <!-- 任务描述 -->
        <el-form-item label="任务描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请输入任务描述"
          />
        </el-form-item>
      </el-form>
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="dialogVisible = false">取 消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确 定</el-button>
      </template>
    </el-dialog>

    <!-- ========== 任务详情弹窗（含步骤列表） ========== -->
    <el-dialog
      v-model="detailDialogVisible"
      title="任务详情"
      width="700px"
      destroy-on-close
    >
      <!-- 任务基本信息 -->
      <el-descriptions :column="2" border>
        <el-descriptions-item label="任务名称">{{ detailData.taskName }}</el-descriptions-item>
        <el-descriptions-item label="任务类型">{{ getTaskTypeLabel(detailData.taskType) }}</el-descriptions-item>
        <el-descriptions-item label="优先级">{{ getPriorityLabel(detailData.priority) }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ getStatusLabel(detailData.status) }}</el-descriptions-item>
        <el-descriptions-item label="Agent数量">{{ detailData.agentCount }}</el-descriptions-item>
        <el-descriptions-item label="超时时间">{{ detailData.timeout }}秒</el-descriptions-item>
        <el-descriptions-item label="目标地址" :span="2">{{ detailData.targetUrl }}</el-descriptions-item>
        <el-descriptions-item label="任务描述" :span="2">{{ detailData.description }}</el-descriptions-item>
      </el-descriptions>

      <!-- 任务步骤列表 -->
      <div class="detail-steps" v-if="detailData.steps && detailData.steps.length">
        <h4 class="steps-title">任务步骤</h4>
        <el-timeline>
          <el-timeline-item
            v-for="(step, index) in detailData.steps"
            :key="index"
            :timestamp="formatTime(step.time)"
            :color="getStepColor(step.status)"
            placement="top"
          >
            <el-card shadow="never" class="step-card">
              <h4>{{ step.name }}</h4>
              <p>{{ step.description }}</p>
              <el-tag size="small" :type="getStepTagType(step.status)">
                {{ step.statusText || step.status }}
              </el-tag>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </div>
      <el-empty v-else description="暂无步骤信息" />
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * AI Agent 任务管理页面逻辑
 * 包含任务列表查询、新增、编辑、删除、执行、查看详情等功能
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete, View, VideoPlay } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 选项常量定义 ====================

/** 任务类型选项列表 */
const taskTypeOptions = [
  { label: '探测任务', value: 'probe' },
  { label: '探测任务', value: 'explore' },
  { label: '压力测试', value: 'stress' },
  { label: '安全扫描', value: 'security' },
  { label: '性能分析', value: 'performance' },
  { label: '数据采集', value: 'collect' }
]

/** 任务状态选项列表 */
const statusOptions = [
  { label: '待执行', value: 'pending' },
  { label: '执行中', value: 'running' },
  { label: '已完成', value: 'completed' },
  { label: '已失败', value: 'failed' },
  { label: '已取消', value: 'cancelled' }
]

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
  taskType: undefined,
  status: undefined
})

/**
 * 获取任务列表数据
 * 调用后端分页查询接口 GET /api/task/list
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/agent/task/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      createBy: item.createBy || item.creatorName || item.creatorId || 'system',
      progress: item.totalSteps ? Math.min(100, Math.floor(((item.currentStep || 0) / item.totalSteps) * 100)) : 0,
      agentCount: item.agentCount || 1,
      timeout: item.timeout || 300,
      targetUrl: item.targetUrl || ''
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取任务列表失败：', error)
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
  queryParams.taskType = undefined
  queryParams.status = undefined
  queryParams.page = 1
  fetchList()
}

// ==================== 任务类型工具方法 ====================

/**
 * 获取任务类型对应的标签文本
 * @param {string} type - 任务类型值
 * @returns {string} 类型中文名称
 */
const getTaskTypeLabel = (type) => {
  const map = { probe: '探测任务', explore: '探测任务', stress: '压力测试', security: '安全扫描', performance: '性能分析', collect: '数据采集' }
  return map[type] || type || '--'
}

/**
 * 获取任务类型对应的 tag 类型样式
 * @param {string} type - 任务类型值
 * @returns {string} Element Plus tag type
 */
const getTaskTypeTag = (type) => {
  const map = { probe: '', explore: '', stress: 'danger', security: 'warning', performance: 'success', collect: 'info' }
  return map[type] || ''
}

// ==================== 优先级工具方法 ====================

/**
 * 获取优先级中文文本
 * @param {string} priority - 优先级值(high/medium/low)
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

// ==================== 状态工具方法 ====================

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
 * 获取进度条状态（用于 el-progress 组件）
 * @param {string} status - 任务状态
 * @returns {string} 进度条状态
 */
const getProgressStatus = (status) => {
  const map = { completed: 'success', failed: 'exception' }
  return map[status] || ''
}

// ==================== 步骤相关工具方法 ====================

/**
 * 获取步骤时间线颜色
 * @param {string} status - 步骤状态
 * @returns {string} 时间线节点颜色
 */
const getStepColor = (status) => {
  const map = { success: '#67c23a', running: '#00bcd4', pending: '#909399', failed: '#f56c6c' }
  return map[status] || '#909399'
}

/**
 * 获取步骤 tag 类型
 * @param {string} status - 步骤状态
 * @returns {string} tag 类型
 */
const getStepTagType = (status) => {
  const map = { success: 'success', running: '', pending: 'info', failed: 'danger' }
  return map[status] || 'info'
}

// ==================== 新增/编辑弹窗 ====================

/** 弹窗可见性 */
const dialogVisible = ref(false)
/** 弹窗标题 */
const dialogTitle = ref('新增任务')
/** 是否为编辑模式 */
const isEdit = ref(false)
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单组件引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  taskName: '',
  taskType: undefined,
  priority: undefined,
  agentCount: 1,
  timeout: 300,
  targetUrl: '',
  description: ''
})

/** 表单校验规则 */
const formRules = {
  taskName: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  taskType: [{ required: true, message: '请选择任务类型', trigger: 'change' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
  agentCount: [{ required: true, message: '请输入Agent数量', trigger: 'blur' }],
  timeout: [{ required: true, message: '请输入超时时间', trigger: 'blur' }],
  targetUrl: [{ required: true, message: '请输入目标地址', trigger: 'blur' }]
}

/** 打开新增任务弹窗 */
const handleAdd = () => {
  dialogTitle.value = '新增任务'
  isEdit.value = false
  dialogVisible.value = true
}

/**
 * 打开编辑任务弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  dialogTitle.value = '编辑任务'
  isEdit.value = true
  // 将行数据复制到表单
  Object.assign(formData, {
    id: row.id,
    taskName: row.taskName,
    taskType: row.taskType,
    priority: row.priority >= 7 ? 'high' : row.priority >= 4 ? 'medium' : (row.priority ? 'low' : row.priority),
    agentCount: row.agentCount,
    timeout: row.timeout,
    targetUrl: row.targetUrl,
    description: row.description
  })
  dialogVisible.value = true
}

/** 重置表单数据 */
const resetForm = () => {
  formData.id = undefined
  formData.taskName = ''
  formData.taskType = undefined
  formData.priority = undefined
  formData.agentCount = 1
  formData.timeout = 300
  formData.targetUrl = ''
  formData.description = ''
}

/**
 * 提交表单（新增或编辑）
 * 新增调用 POST /api/task/add，编辑调用 PUT /api/task/update
 */
const handleSubmit = async () => {
  // 校验表单
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const payload = {
      ...formData,
      priority: formData.priority === 'high' ? 8 : formData.priority === 'low' ? 3 : 5,
      taskType: formData.taskType === 'explore' ? 'probe' : formData.taskType
    }
    if (isEdit.value) {
      // 编辑模式：调用更新接口
      await request.put(`/agent/task/${formData.id}`, payload)
      ElMessage.success('任务更新成功')
    } else {
      // 新增模式：调用新增接口
      await request.post('/agent/task', payload)
      ElMessage.success('任务创建成功')
    }
    dialogVisible.value = false
    fetchList() // 刷新列表
  } catch (error) {
    console.error('提交任务失败：', error)
  } finally {
    submitLoading.value = false
  }
}

// ==================== 删除任务 ====================

/**
 * 删除任务
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除任务「${row.taskName}」吗？`, '删除确认', {
    confirmButtonText: '确 定',
    cancelButtonText: '取 消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/agent/task/${row.id}`)
      ElMessage.success('删除成功')
      fetchList() // 刷新列表
    } catch (error) {
      console.error('删除任务失败：', error)
    }
  }).catch(() => {
    // 用户取消删除，不做处理
  })
}

// ==================== 任务执行 ====================

/**
 * 执行任务
 * 调用 POST /api/task/execute/:id 触发任务执行
 * @param {Object} row - 当前行数据
 */
const handleExecute = (row) => {
  ElMessageBox.confirm(`确定要执行任务「${row.taskName}」吗？`, '执行确认', {
    confirmButtonText: '确认执行',
    cancelButtonText: '取 消',
    type: 'info'
  }).then(async () => {
    try {
      await request.post(`/agent/task/execute/${row.id}`)
      ElMessage.success('任务已开始执行')
      fetchList() // 刷新列表以更新状态
    } catch (error) {
      console.error('执行任务失败：', error)
    }
  }).catch(() => {
    // 用户取消执行
  })
}

// ==================== 任务详情 ====================

/** 详情弹窗可见性 */
const detailDialogVisible = ref(false)
/** 详情数据（含步骤列表） */
const detailData = ref({})

/**
 * 查看任务详情
 * 调用 GET /api/task/detail/:id 获取任务详情及步骤信息
 * @param {Object} row - 当前行数据
 */
const handleDetail = async (row) => {
  try {
    const res = await request.get(`/agent/task/${row.id}`)
    const data = res.data || {}
    detailData.value = {
      ...data,
      steps: (data.steps || []).map((s) => ({
        ...s,
        name: s.stepName,
        description: s.outputData || s.inputData || '--',
        time: s.updateTime || s.createTime,
        statusText: s.status
      }))
    }
    detailDialogVisible.value = true
  } catch (error) {
    console.error('获取任务详情失败：', error)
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
.task-management {
  padding: 20px;
  background: #f0f2f5;
  min-height: 100%;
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

.table-toolbar {
  display: flex;
  justify-content: flex-start;
  margin-bottom: 16px;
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

/* ========== 主按钮颜色覆盖 ========== */
.table-toolbar :deep(.el-button--primary) {
  background-color: #00bcd4;
  border-color: #00bcd4;
}

.table-toolbar :deep(.el-button--primary:hover) {
  background-color: #0097a7;
  border-color: #0097a7;
}

/* ========== 详情弹窗步骤标题 ========== */
.detail-steps {
  margin-top: 24px;
}

.steps-title {
  font-size: 16px;
  font-weight: 600;
  color: #0d2137;
  margin-bottom: 16px;
  padding-left: 10px;
  border-left: 3px solid #00bcd4;
}

/* ========== 步骤卡片 ========== */
.step-card {
  margin-bottom: 4px;
}

.step-card h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #0d2137;
}

.step-card p {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #666;
}
</style>
