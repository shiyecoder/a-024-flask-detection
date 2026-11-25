<!--
  区块链节点管理页面
  功能：节点的增删改查、启动/停止控制
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="node-management">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 节点名称搜索 -->
        <el-form-item label="节点名称">
          <el-input
            v-model="queryParams.nodeName"
            placeholder="请输入节点名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 节点类型下拉筛选 -->
        <el-form-item label="节点类型">
          <el-select
            v-model="queryParams.nodeType"
            placeholder="全部"
            clearable
            style="min-width: 200px"
          >
            <el-option label="全节点" value="full" />
            <el-option label="轻节点" value="light" />
            <el-option label="共识节点" value="consensus" />
            <el-option label="验证节点" value="validator" />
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
            <el-option label="在线" value="active" />
            <el-option label="离线" value="inactive" />
            <el-option label="同步中" value="syncing" />
            <el-option label="异常" value="error" />
          </el-select>
        </el-form-item>
        <!-- 搜索与重置按钮 -->
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 操作按钮与数据表格区域 -->
    <el-card class="table-card" shadow="hover">
      <!-- 顶部操作栏 -->
      <div class="table-toolbar">
        <el-button type="primary" :icon="Plus" @click="handleAdd">新增节点</el-button>
      </div>

      <!-- 节点列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <!-- 节点名称 -->
        <el-table-column prop="nodeName" label="节点名称" show-overflow-tooltip />
        <!-- 节点类型：使用 tag 展示 -->
        <el-table-column label="节点类型" align="center">
          <template #default="{ row }">
            <el-tag :type="nodeTypeTag(row.nodeType)">
              {{ nodeTypeLabel(row.nodeType) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- IP地址 -->
        <el-table-column prop="ip" label="IP地址" show-overflow-tooltip />
        <!-- 端口 -->
        <el-table-column prop="port" label="端口" align="center" />
        <!-- 当前区块高度 -->
        <el-table-column prop="blockHeight" label="当前区块高度" align="center" />
        <!-- 连接数 -->
        <el-table-column prop="connections" label="连接数" align="center" />
        <!-- TPS -->
        <el-table-column prop="tps" label="TPS" align="center" />
        <!-- 状态列：使用不同颜色的 tag 展示 -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 最后心跳时间 -->
        <el-table-column label="最后心跳时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.lastHeartbeat) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
            <!-- 在线状态时显示停止按钮，否则显示启动按钮 -->
            <el-button
              v-if="row.status === 'active' || row.status === 'syncing' || row.status === 'online'"
              type="warning"
              link
              @click="handleStop(row)"
            >停止</el-button>
            <el-button
              v-else
              type="success"
              link
              @click="handleStart(row)"
            >启动</el-button>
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

    <!-- 新增/编辑节点弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="560px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <!-- 节点名称 -->
        <el-form-item label="节点名称" prop="nodeName">
          <el-input v-model="formData.nodeName" placeholder="请输入节点名称" />
        </el-form-item>
        <!-- 节点类型选择 -->
        <el-form-item label="节点类型" prop="nodeType">
          <el-select v-model="formData.nodeType" placeholder="请选择节点类型" style="width: 100%">
            <el-option label="全节点" value="full" />
            <el-option label="轻节点" value="light" />
            <el-option label="共识节点" value="consensus" />
            <el-option label="验证节点" value="validator" />
          </el-select>
        </el-form-item>
        <!-- IP地址 -->
        <el-form-item label="IP地址" prop="ip">
          <el-input v-model="formData.ip" placeholder="请输入IP地址" />
        </el-form-item>
        <!-- 端口号 -->
        <el-form-item label="端口号" prop="port">
          <el-input-number v-model="formData.port" :min="1" :max="65535" placeholder="请输入端口号" style="width: 100%" />
        </el-form-item>
        <!-- 共识算法选择 -->
        <el-form-item label="共识算法" prop="consensusAlgorithm">
          <el-select v-model="formData.consensusAlgorithm" placeholder="请选择共识算法" style="width: 100%">
            <el-option label="PoW（工作量证明）" value="PoW" />
            <el-option label="PoS（权益证明）" value="PoS" />
            <el-option label="PBFT（拜占庭容错）" value="PBFT" />
            <el-option label="DPoS（委托权益证明）" value="DPoS" />
          </el-select>
        </el-form-item>
        <!-- 描述 -->
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入节点描述"
          />
        </el-form-item>
      </el-form>
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="dialogVisible = false">取 消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 区块链节点管理页面逻辑
 * 包含节点列表查询、新增、编辑、删除、启动/停止等功能
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 节点类型与状态映射 ====================

/**
 * 获取节点类型标签文本
 * @param {string} type - 节点类型值
 * @returns {string} 节点类型中文名称
 */
const nodeTypeLabel = (type) => {
  const map = { full: '全节点', light: '轻节点', consensus: '共识节点', validator: '验证节点' }
  return map[type] || type
}

/**
 * 获取节点类型 tag 颜色
 * @param {string} type - 节点类型值
 * @returns {string} Element Plus tag type
 */
const nodeTypeTag = (type) => {
  const map = { full: '', light: 'info', consensus: 'warning', validator: 'success' }
  return map[type] || 'info'
}

/**
 * 获取状态标签文本
 * @param {string} status - 状态值
 * @returns {string} 状态中文名称
 */
const statusLabel = (status) => {
  const map = { active: '在线', inactive: '离线', online: '在线', offline: '离线', syncing: '同步中', error: '异常' }
  return map[status] || status
}

/**
 * 获取状态 tag 颜色类型
 * @param {string} status - 状态值
 * @returns {string} Element Plus tag type
 */
const statusTagType = (status) => {
  const map = { active: 'success', inactive: 'info', online: 'success', offline: 'info', syncing: 'warning', error: 'danger' }
  return map[status] || 'info'
}

// ==================== 列表相关 ====================

/** 表格数据 */
const tableData = ref([])
/** 数据总量（分页） */
const total = ref(0)
/** 列表加载状态 */
const loading = ref(false)

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  nodeName: '',
  nodeType: undefined,
  status: undefined
})

/**
 * 获取节点列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/blockchain/node/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      ip: item.ip || item.nodeAddress || '--',
      port: item.port || item.nodePort || '--',
      connections: item.connections || item.connectedPeers || 0,
      tps: item.tps || item.cpuUsage || 0,
      consensusAlgorithm: item.consensusAlgorithm || 'PoW',
      description: item.description || ''
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取节点列表失败：', error)
  } finally {
    loading.value = false
  }
}

/** 搜索按钮点击：重置页码后查询 */
const handleSearch = () => {
  queryParams.page = 1
  fetchList()
}

/** 重置搜索条件 */
const handleReset = () => {
  queryParams.nodeName = ''
  queryParams.nodeType = undefined
  queryParams.status = undefined
  queryParams.page = 1
  fetchList()
}

// ==================== 弹窗表单相关 ====================

/** 弹窗显示状态 */
const dialogVisible = ref(false)
/** 是否为编辑模式 */
const isEdit = ref(false)
/** 弹窗标题（根据编辑/新增动态变更） */
const dialogTitle = computed(() => (isEdit.value ? '编辑节点' : '新增节点'))
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  nodeName: '',
  nodeType: undefined,
  ip: '',
  port: undefined,
  consensusAlgorithm: undefined,
  description: ''
})

/** 表单验证规则 */
const formRules = reactive({
  nodeName: [{ required: true, message: '请输入节点名称', trigger: 'blur' }],
  nodeType: [{ required: true, message: '请选择节点类型', trigger: 'change' }],
  ip: [{ required: true, message: '请输入IP地址', trigger: 'blur' }],
  port: [{ required: true, message: '请输入端口号', trigger: 'blur' }],
  consensusAlgorithm: [{ required: true, message: '请选择共识算法', trigger: 'change' }]
})

// ==================== 增删改操作 ====================

/** 打开新增节点弹窗 */
const handleAdd = () => {
  isEdit.value = false
  dialogVisible.value = true
}

/**
 * 打开编辑节点弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    id: row.id,
    nodeName: row.nodeName,
    nodeType: row.nodeType,
    ip: row.ip || row.nodeAddress,
    port: row.port || row.nodePort,
    consensusAlgorithm: row.consensusAlgorithm,
    description: row.description
  })
  dialogVisible.value = true
}

/** 提交表单（新增或编辑） */
const handleSubmit = async () => {
  // 表单校验
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    if (isEdit.value) {
      // 编辑节点
      await request.put(`/blockchain/node/${formData.id}`, {
        ...formData,
        nodeAddress: formData.ip,
        nodePort: formData.port
      })
      ElMessage.success('编辑节点成功')
    } else {
      // 新增节点
      await request.post('/blockchain/node', {
        ...formData,
        nodeAddress: formData.ip,
        nodePort: formData.port
      })
      ElMessage.success('新增节点成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (error) {
    console.error('提交失败：', error)
  } finally {
    submitLoading.value = false
  }
}

/**
 * 删除节点
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确认删除节点「${row.nodeName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/blockchain/node/${row.id}`)
      ElMessage.success('删除成功')
      fetchList()
    } catch (error) {
      console.error('删除节点失败：', error)
    }
  }).catch(() => {})
}

/**
 * 启动节点
 * @param {Object} row - 当前行数据
 */
const handleStart = (row) => {
  ElMessageBox.confirm(`确认启动节点「${row.nodeName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'info'
  }).then(async () => {
    try {
      await request.post(`/blockchain/node/start/${row.id}`)
      ElMessage.success('节点启动成功')
      fetchList()
    } catch (error) {
      console.error('启动节点失败：', error)
    }
  }).catch(() => {})
}

/**
 * 停止节点
 * @param {Object} row - 当前行数据
 */
const handleStop = (row) => {
  ElMessageBox.confirm(`确认停止节点「${row.nodeName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.post(`/blockchain/node/stop/${row.id}`)
      ElMessage.success('节点已停止')
      fetchList()
    } catch (error) {
      console.error('停止节点失败：', error)
    }
  }).catch(() => {})
}

/** 弹窗关闭后重置表单数据 */
const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(formData, {
    id: undefined,
    nodeName: '',
    nodeType: undefined,
    ip: '',
    port: undefined,
    consensusAlgorithm: undefined,
    description: ''
  })
}

// ==================== 生命周期 ====================

/** 页面挂载后加载节点列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.node-management {
  padding: 16px;
}

/* 搜索卡片 */
.search-card {
  margin-bottom: 16px;
}
.search-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

/* 表格工具栏 */
.table-toolbar {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-start;
}

/* 分页容器 */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 主题色按钮覆盖 */
:deep(.el-button--primary) {
  background-color: #00bcd4;
  border-color: #00bcd4;
}
:deep(.el-button--primary:hover) {
  background-color: #00a5bb;
  border-color: #00a5bb;
}

/* 分页组件主题色 */
:deep(.el-pagination.is-background .el-pager li.is-active) {
  background-color: #00bcd4;
}

/* 表格表头深蓝色 */
:deep(.el-table th.el-table__cell) {
  background-color: #0d2137;
  color: #ffffff;
}
</style>
