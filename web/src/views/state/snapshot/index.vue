<template>
  <!-- 状态快照页面 -->
  <div class="snapshot-container">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline>
        <!-- 快照名称搜索 -->
        <el-form-item label="快照名称">
          <el-input
            v-model="queryParams.snapshotName"
            placeholder="请输入快照名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 快照类型下拉筛选 -->
        <el-form-item label="快照类型">
          <el-select
            v-model="queryParams.snapshotType"
            placeholder="请选择快照类型"
            clearable
            style="min-width: 200px"
          >
            <el-option label="全量快照" value="全量快照" />
            <el-option label="增量快照" value="增量快照" />
            <el-option label="差异快照" value="差异快照" />
            <el-option label="自动快照" value="auto" />
            <el-option label="手动快照" value="manual" />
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
            <el-option label="已完成" value="已完成" />
            <el-option label="创建中" value="创建中" />
            <el-option label="已失败" value="已失败" />
            <el-option label="已验证" value="1" />
            <el-option label="未验证" value="0" />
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

    <!-- 操作按钮与列表区域 -->
    <el-card class="table-card" shadow="hover">
      <!-- 新增按钮 -->
      <div class="table-header">
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>新增快照
        </el-button>
      </div>

      <!-- 快照列表表格 -->
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="snapshotName" label="快照名称" show-overflow-tooltip />
        <!-- 快照类型tag -->
        <el-table-column prop="snapshotType" label="快照类型">
          <template #default="{ row }">
            <el-tag :type="getSnapshotTypeTag(row.snapshotType)">
              {{ getSnapshotTypeLabel(row.snapshotType) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="dataSize" label="数据大小" />
        <el-table-column prop="blockHeight" label="区块高度" />
        <!-- 状态哈希，code样式截断显示 -->
        <el-table-column prop="stateHash" label="状态哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.stateHash }}</code>
          </template>
        </el-table-column>
        <!-- 状态tag -->
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ row.statusText }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 创建时间格式化 -->
        <el-table-column prop="createTime" label="创建时间">
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <el-button type="warning" link @click="handleRestore(row)">恢复</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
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

    <!-- 新增快照弹窗 -->
    <el-dialog
      v-model="addDialogVisible"
      title="新增快照"
      width="500px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <!-- 快照名称 -->
        <el-form-item label="快照名称" prop="snapshotName">
          <el-input v-model="form.snapshotName" placeholder="请输入快照名称" />
        </el-form-item>
        <!-- 快照类型选择 -->
        <el-form-item label="快照类型" prop="snapshotType">
          <el-select v-model="form.snapshotType" placeholder="请选择快照类型" style="width: 100%">
            <el-option label="全量快照" value="全量快照" />
            <el-option label="增量快照" value="增量快照" />
            <el-option label="差异快照" value="差异快照" />
          </el-select>
        </el-form-item>
        <!-- 描述 -->
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入快照描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取 消</el-button>
        <el-button type="primary" @click="submitAdd">确 定</el-button>
      </template>
    </el-dialog>

    <!-- 快照详情弹窗 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="快照详情"
      width="700px"
      destroy-on-close
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="快照名称">{{ detailData.snapshotName }}</el-descriptions-item>
        <el-descriptions-item label="快照类型">
          <el-tag :type="getSnapshotTypeTag(detailData.snapshotType)">
            {{ getSnapshotTypeLabel(detailData.snapshotType) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="数据大小">{{ detailData.dataSize }}</el-descriptions-item>
        <el-descriptions-item label="区块高度">{{ detailData.blockHeight }}</el-descriptions-item>
        <el-descriptions-item label="状态哈希" :span="2">
          <code>{{ detailData.stateHash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusTag(detailData.status)">{{ detailData.statusText }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatTime(detailData.createTime) }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ detailData.description }}</el-descriptions-item>
      </el-descriptions>
      <!-- 状态数据JSON预览 -->
      <div class="json-preview" v-if="detailData.stateData">
        <h4>状态数据预览</h4>
        <pre class="json-block">{{ formatJSON(detailData.stateData) }}</pre>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 状态快照页面
 * 功能：快照的新增、删除、查看详情、恢复，支持分页、搜索
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus } from '@element-plus/icons-vue'
import { formatTime } from '@/utils/time'
import request from '@/utils/request'

// ==================== 搜索与列表相关 ====================

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  snapshotName: '',
  snapshotType: '',
  status: ''
})

/** 列表数据 */
const tableData = ref([])
/** 数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 获取快照列表数据 */
const getList = async () => {
  loading.value = true
  try {
    const res = await request.get('/state/snapshot/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      status: item.isVerified,
      statusText: item.isVerified === 1 ? '已验证' : '未验证'
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取快照列表失败:', error)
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
  queryParams.snapshotName = ''
  queryParams.snapshotType = ''
  queryParams.status = ''
  queryParams.page = 1
  getList()
}

// ==================== 标签样式工具函数 ====================

/** 根据快照类型获取tag类型 */
const getSnapshotTypeTag = (type) => {
  const map = {
    '全量快照': 'primary',
    '增量快照': 'success',
    '差异快照': 'warning',
    auto: 'success',
    manual: 'primary'
  }
  return map[type] || 'info'
}

const getSnapshotTypeLabel = (type) => {
  const map = { auto: '自动快照', manual: '手动快照' }
  return map[type] || type
}

/** 根据状态获取tag类型 */
const getStatusTag = (status) => {
  const map = {
    '已完成': 'success',
    '创建中': 'warning',
    '已失败': 'danger',
    1: 'success',
    0: 'info'
  }
  return map[status] || 'info'
}

/** 格式化JSON字符串用于预览 */
const formatJSON = (data) => {
  try {
    if (typeof data === 'string') {
      return JSON.stringify(JSON.parse(data), null, 2)
    }
    return JSON.stringify(data, null, 2)
  } catch {
    return data
  }
}

// ==================== 新增快照弹窗 ====================

/** 新增弹窗可见性 */
const addDialogVisible = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 新增表单数据 */
const form = reactive({
  snapshotName: '',
  snapshotType: '',
  description: ''
})

/** 表单校验规则 */
const rules = {
  snapshotName: [{ required: true, message: '请输入快照名称', trigger: 'blur' }],
  snapshotType: [{ required: true, message: '请选择快照类型', trigger: 'change' }]
}

/** 打开新增弹窗 */
const handleAdd = () => {
  form.snapshotName = ''
  form.snapshotType = ''
  form.description = ''
  addDialogVisible.value = true
}

/** 提交新增快照 */
const submitAdd = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await request.post('/state/snapshot', form)
      ElMessage.success('新增快照成功')
      addDialogVisible.value = false
      getList()
    } catch (error) {
      console.error('新增快照失败:', error)
    }
  })
}

// ==================== 快照详情弹窗 ====================

/** 详情弹窗可见性 */
const detailDialogVisible = ref(false)
/** 详情数据 */
const detailData = ref({})

/** 查看快照详情 */
const handleDetail = async (row) => {
  try {
    const res = await request.get(`/state/snapshot/${row.id}`)
    detailData.value = res.data || {}
    detailDialogVisible.value = true
  } catch (error) {
    console.error('获取快照详情失败:', error)
  }
}

// ==================== 恢复与删除操作 ====================

/** 恢复快照，需确认操作 */
const handleRestore = (row) => {
  ElMessageBox.confirm(
    `确定要恢复快照「${row.snapshotName}」吗？恢复操作将覆盖当前状态数据，请谨慎操作！`,
    '恢复确认',
    {
      confirmButtonText: '确定恢复',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await request.post(`/state/verify/${row.id}`)
      ElMessage.success('快照校验已执行')
      getList()
    } catch (error) {
      console.error('恢复快照失败:', error)
    }
  }).catch(() => {})
}

/** 删除快照 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除快照「${row.snapshotName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/state/snapshot/${row.id}`)
      ElMessage.success('删除成功')
      getList()
    } catch (error) {
      console.error('删除快照失败:', error)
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
.snapshot-container {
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

/* 表格头部操作栏 */
.table-header {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-start;
}

/* 分页区域 */
.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 哈希值code样式 */
.hash-code {
  font-family: 'Courier New', monospace;
  font-size: 12px;
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
  color: #0d2137;
  display: inline-block;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* JSON预览区域 */
.json-preview {
  margin-top: 20px;
}
.json-preview h4 {
  margin-bottom: 10px;
  color: #0d2137;
}
.json-block {
  background: #0d2137;
  color: #00bcd4;
  padding: 16px;
  border-radius: 8px;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  max-height: 400px;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-all;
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
