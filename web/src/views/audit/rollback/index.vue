<template>
  <!-- 回滚记录页面 -->
  <div class="rollback-container">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline>
        <!-- 回滚类型下拉筛选 -->
        <el-form-item label="回滚类型">
          <el-select
            v-model="queryParams.rollbackType"
            placeholder="请选择回滚类型"
            clearable
            style="min-width: 200px"
          >
            <el-option label="交易回滚" value="交易回滚" />
            <el-option label="状态回滚" value="状态回滚" />
            <el-option label="合约回滚" value="合约回滚" />
          </el-select>
        </el-form-item>
        <!-- 状态下拉筛选 -->
        <el-form-item label="状态">
          <el-select
            v-model="queryParams.status"
            placeholder="请选择状态"
            clearable
            style="min-width: 200px"
          >
            <el-option label="待执行" value="待执行" />
            <el-option label="执行中" value="执行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已失败" value="已失败" />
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

    <!-- 回滚记录列表表格 -->
    <el-card class="table-card" shadow="hover">
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="rollbackId" label="回滚ID" show-overflow-tooltip />
        <!-- 回滚类型tag -->
        <el-table-column prop="rollbackType" label="回滚类型">
          <template #default="{ row }">
            <el-tag :type="getRollbackTypeTag(row.rollbackType)">
              {{ row.rollbackType }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="targetId" label="目标ID" show-overflow-tooltip />
        <!-- 状态tag -->
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="triggerReason" label="触发原因" show-overflow-tooltip />
        <el-table-column prop="operator" label="操作人" />
        <!-- 创建时间格式化 -->
        <el-table-column prop="createTime" label="创建时间">
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
          </template>
        </el-table-column>
        <!-- 完成时间格式化 -->
        <el-table-column prop="completeTime" label="完成时间">
          <template #default="{ row }">
            {{ row.completeTime ? formatTime(row.completeTime) : '-' }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <!-- 只有待执行状态的记录才显示执行按钮 -->
            <el-button
              v-if="row.status === 'pending' || row.status === '待执行'"
              type="warning"
              link
              @click="handleExecute(row)"
            >
              执行回滚
            </el-button>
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

    <!-- 回滚详情弹窗 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="回滚详情"
      width="750px"
      destroy-on-close
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="回滚ID">{{ detailData.rollbackId }}</el-descriptions-item>
        <el-descriptions-item label="回滚类型">
          <el-tag :type="getRollbackTypeTag(detailData.rollbackType)">
            {{ detailData.rollbackType }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="目标ID">{{ detailData.targetId }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusTag(detailData.status)">{{ detailData.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="触发原因" :span="2">{{ detailData.triggerReason }}</el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detailData.operator }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatTime(detailData.createTime) }}</el-descriptions-item>
        <el-descriptions-item label="完成时间" :span="2">
          {{ detailData.completeTime ? formatTime(detailData.completeTime) : '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 回滚前后状态对比 -->
      <div class="state-compare" v-if="detailData.beforeState || detailData.afterState">
        <h4>状态对比</h4>
        <el-row :gutter="16">
          <!-- 回滚前状态 -->
          <el-col :span="12">
            <div class="compare-label">回滚前</div>
            <pre class="json-block json-before">{{ formatJSON(detailData.beforeState) }}</pre>
          </el-col>
          <!-- 回滚后状态 -->
          <el-col :span="12">
            <div class="compare-label">回滚后</div>
            <pre class="json-block json-after">{{ formatJSON(detailData.afterState) }}</pre>
          </el-col>
        </el-row>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 回滚记录页面
 * 功能：查看回滚记录、查看详情、手动执行回滚，支持分页、搜索
 * 包含回滚前后的状态对比展示
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { formatTime } from '@/utils/time'
import request from '@/utils/request'

// ==================== 搜索与列表相关 ====================

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  rollbackType: '',
  status: ''
})

/** 列表数据 */
const tableData = ref([])
/** 数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 获取回滚记录列表数据 */
const getList = async () => {
  loading.value = true
  try {
    const res = await request.get('/audit/rollback/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      rollbackId: item.rollbackId || item.id,
      rollbackType: item.rollbackType || '状态回滚',
      targetId: item.targetId || item.taskId,
      triggerReason: item.triggerReason || item.rollbackReason,
      completeTime: item.completeTime || null,
      status: item.status
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取回滚记录列表失败:', error)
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
  queryParams.rollbackType = ''
  queryParams.status = ''
  queryParams.page = 1
  getList()
}

// ==================== 标签样式工具函数 ====================

/** 根据回滚类型获取tag类型 */
const getRollbackTypeTag = (type) => {
  const map = {
    '交易回滚': 'warning',
    '状态回滚': 'primary',
    '合约回滚': 'danger'
  }
  return map[type] || 'info'
}

/** 根据状态获取tag类型 */
const getStatusTag = (status) => {
  const map = {
    '待执行': 'info',
    '执行中': 'warning',
    '已完成': 'success',
    '已失败': 'danger',
    pending: 'info',
    running: 'warning',
    success: 'success',
    failed: 'danger'
  }
  return map[status] || 'info'
}

/** 格式化JSON字符串 */
const formatJSON = (data) => {
  if (!data) return '无数据'
  try {
    if (typeof data === 'string') {
      return JSON.stringify(JSON.parse(data), null, 2)
    }
    return JSON.stringify(data, null, 2)
  } catch {
    return data
  }
}

// ==================== 详情弹窗 ====================

/** 详情弹窗可见性 */
const detailDialogVisible = ref(false)
/** 详情数据 */
const detailData = ref({})

/** 查看回滚详情 */
const handleDetail = (row) => {
  detailData.value = { ...row }
  detailDialogVisible.value = true
}

// ==================== 执行回滚操作 ====================

/** 手动执行回滚，需确认弹窗 */
const handleExecute = (row) => {
  ElMessageBox.confirm(
    `确定要执行回滚操作吗？回滚ID：${row.rollbackId}，此操作不可逆，请谨慎操作！`,
    '执行回滚确认',
    {
      confirmButtonText: '确定执行',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await request.post(`/audit/rollback/execute/${row.id}`)
      ElMessage.success('回滚执行成功')
      getList()
    } catch (error) {
      console.error('执行回滚失败:', error)
    }
  }).catch(() => {})
}

// ==================== 生命周期 ====================

/** 页面加载时获取列表 */
onMounted(() => {
  getList()
})
</script>

<style scoped>
/* 页面容器 */
.rollback-container {
  padding: 20px;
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

/* 状态对比区域 */
.state-compare {
  margin-top: 20px;
}
.state-compare h4 {
  margin-bottom: 12px;
  color: #0d2137;
  font-size: 15px;
}
.compare-label {
  font-weight: bold;
  margin-bottom: 8px;
  color: #606266;
  font-size: 14px;
}

/* JSON展示块 */
.json-block {
  padding: 14px;
  border-radius: 8px;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  max-height: 350px;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-all;
}
/* 回滚前JSON样式 */
.json-before {
  background: #0d2137;
  color: #f56c6c;
}
/* 回滚后JSON样式 */
.json-after {
  background: #0d2137;
  color: #00bcd4;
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
