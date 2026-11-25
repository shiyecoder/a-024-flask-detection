<!--
  智能合约管理页面
  功能：合约的增删改查、部署、查看执行历史
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="contract-management">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 合约名称搜索 -->
        <el-form-item label="合约名称">
          <el-input
            v-model="queryParams.contractName"
            placeholder="请输入合约名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 合约状态下拉筛选 -->
        <el-form-item label="合约状态">
          <el-select
            v-model="queryParams.status"
            placeholder="全部"
            clearable
            style="min-width: 200px"
          >
            <el-option label="草稿" value="draft" />
            <el-option label="已部署" value="deployed" />
            <el-option label="已暂停" value="paused" />
            <el-option label="已废弃" value="deprecated" />
            <el-option label="已部署" value="active" />
            <el-option label="已暂停" value="inactive" />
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
        <el-button type="primary" :icon="Plus" @click="handleAdd">新增合约</el-button>
      </div>

      <!-- 合约列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <!-- 合约名称 -->
        <el-table-column prop="contractName" label="合约名称" show-overflow-tooltip />
        <!-- 合约地址：使用 code 样式 -->
        <el-table-column label="合约地址" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.contractAddress || '--' }}</code>
          </template>
        </el-table-column>
        <!-- 版本号 -->
        <el-table-column prop="version" label="版本号" align="center" />
        <!-- 合约类型 -->
        <el-table-column label="合约类型" align="center">
          <template #default="{ row }">
            {{ contractTypeLabel(row.contractType) }}
          </template>
        </el-table-column>
        <!-- 状态tag -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 创建人 -->
        <el-table-column prop="creator" label="创建人" show-overflow-tooltip />
        <!-- 部署时间 -->
        <el-table-column label="部署时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.deployTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center" min-width="220">
          <template #default="{ row }">
            <el-button type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
            <!-- 只有草稿状态可以部署 -->
            <el-button
              type="success"
              link
              @click="handleDeploy(row)"
              :disabled="row.status !== 'draft'"
            >部署</el-button>
            <el-button type="info" link @click="handleViewHistory(row)">执行历史</el-button>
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

    <!-- 新增/编辑合约弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="640px"
      destroy-on-close
      @closed="resetForm"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <!-- 合约名称 -->
        <el-form-item label="合约名称" prop="contractName">
          <el-input v-model="formData.contractName" placeholder="请输入合约名称" />
        </el-form-item>
        <!-- 合约类型选择 -->
        <el-form-item label="合约类型" prop="contractType">
          <el-select v-model="formData.contractType" placeholder="请选择合约类型" style="width: 100%">
            <el-option label="并发控制" value="concurrency" />
            <el-option label="状态同步" value="state_sync" />
            <el-option label="访问控制" value="access_control" />
            <el-option label="数据验证" value="data_validation" />
          </el-select>
        </el-form-item>
        <!-- 版本号 -->
        <el-form-item label="版本号" prop="version">
          <el-input v-model="formData.version" placeholder="请输入版本号，如 1.0.0" />
        </el-form-item>
        <!-- 合约代码：使用 textarea，高度 200px -->
        <el-form-item label="合约代码" prop="sourceCode">
          <el-input
            v-model="formData.sourceCode"
            type="textarea"
            placeholder="请输入合约代码"
            :input-style="{ height: '200px', fontFamily: 'Courier New, monospace' }"
          />
        </el-form-item>
        <!-- 描述 -->
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入合约描述"
          />
        </el-form-item>
      </el-form>
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="dialogVisible = false">取 消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确 定</el-button>
      </template>
    </el-dialog>

    <!-- 执行历史弹窗 -->
    <el-dialog
      v-model="historyVisible"
      title="执行历史记录"
      width="800px"
      destroy-on-close
    >
      <!-- 执行历史列表表格 -->
      <el-table
        :data="historyList"
        v-loading="historyLoading"
        stripe
        border
        style="width: 100%"
        max-height="400"
      >
        <!-- 执行编号 -->
        <el-table-column prop="id" label="编号" align="center" width="80" />
        <!-- 交易哈希 -->
        <el-table-column label="交易哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.txHash }}</code>
          </template>
        </el-table-column>
        <!-- 调用方法 -->
        <el-table-column prop="method" label="调用方法" show-overflow-tooltip />
        <!-- 调用者 -->
        <el-table-column prop="caller" label="调用者" show-overflow-tooltip />
        <!-- 执行结果 -->
        <el-table-column label="执行结果" align="center">
          <template #default="{ row }">
            <el-tag :type="row.result === 'success' ? 'success' : 'danger'">
              {{ row.result === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- Gas消耗 -->
        <el-table-column prop="gasUsed" label="Gas消耗" align="center" />
        <!-- 执行时间 -->
        <el-table-column label="执行时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.executeTime) }}
          </template>
        </el-table-column>
      </el-table>
      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="historyVisible = false">关 闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 智能合约管理页面逻辑
 * 包含合约列表查询、新增、编辑、删除、部署、查看执行历史等功能
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 合约类型与状态映射 ====================

/**
 * 获取合约类型标签文本
 * @param {string} type - 合约类型值
 * @returns {string} 合约类型中文名称
 */
const contractTypeLabel = (type) => {
  const map = {
    concurrency: '并发控制',
    state_sync: '状态同步',
    access_control: '访问控制',
    data_validation: '数据验证',
    '': '通用'
  }
  return map[type] || type
}

/**
 * 获取合约状态标签文本
 * @param {string} status - 状态值
 * @returns {string} 状态中文名称
 */
const statusLabel = (status) => {
  const map = { draft: '草稿', deployed: '已部署', paused: '已暂停', deprecated: '已废弃', active: '已部署', inactive: '已暂停' }
  return map[status] || status
}

/**
 * 获取状态 tag 颜色类型
 * @param {string} status - 状态值
 * @returns {string} Element Plus tag type
 */
const statusTagType = (status) => {
  const map = { draft: 'info', deployed: 'success', paused: 'warning', deprecated: 'danger', active: 'success', inactive: 'warning' }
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
  contractName: '',
  status: undefined
})

/**
 * 获取合约列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/blockchain/contract/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      contractType: item.contractType || 'concurrency',
      creator: item.creator || item.deployer || 'system',
      sourceCode: item.sourceCode || item.contractCode || ''
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取合约列表失败：', error)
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
  queryParams.contractName = ''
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
const dialogTitle = computed(() => (isEdit.value ? '编辑合约' : '新增合约'))
/** 提交按钮加载状态 */
const submitLoading = ref(false)
/** 表单引用 */
const formRef = ref(null)

/** 表单数据 */
const formData = reactive({
  id: undefined,
  contractName: '',
  contractType: undefined,
  version: '',
  sourceCode: '',
  description: ''
})

/** 表单验证规则 */
const formRules = reactive({
  contractName: [{ required: true, message: '请输入合约名称', trigger: 'blur' }],
  contractType: [{ required: true, message: '请选择合约类型', trigger: 'change' }],
  version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
  sourceCode: [{ required: true, message: '请输入合约代码', trigger: 'blur' }]
})

// ==================== 增删改操作 ====================

/** 打开新增合约弹窗 */
const handleAdd = () => {
  isEdit.value = false
  dialogVisible.value = true
}

/**
 * 打开编辑合约弹窗
 * @param {Object} row - 当前行数据
 */
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    id: row.id,
    contractName: row.contractName,
    contractType: row.contractType || 'concurrency',
    version: row.version,
    sourceCode: row.sourceCode || row.contractCode,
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
      // 编辑合约
      await request.put(`/blockchain/contract/${formData.id}`, {
        ...formData,
        contractCode: formData.sourceCode
      })
      ElMessage.success('编辑合约成功')
    } else {
      // 新增合约
      await request.post('/blockchain/contract', {
        ...formData,
        contractCode: formData.sourceCode
      })
      ElMessage.success('新增合约成功')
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
 * 删除合约
 * @param {Object} row - 当前行数据
 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确认删除合约「${row.contractName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/blockchain/contract/${row.id}`)
      ElMessage.success('删除成功')
      fetchList()
    } catch (error) {
      console.error('删除合约失败：', error)
    }
  }).catch(() => {})
}

/**
 * 部署合约
 * @param {Object} row - 当前行数据
 */
const handleDeploy = (row) => {
  ElMessageBox.confirm(`确认部署合约「${row.contractName}」吗？部署后将无法修改代码。`, '部署确认', {
    confirmButtonText: '确定部署',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.put(`/blockchain/contract/${row.id}`, { status: 'deployed' })
      ElMessage.success('合约部署成功')
      fetchList()
    } catch (error) {
      console.error('部署合约失败：', error)
    }
  }).catch(() => {})
}

/** 弹窗关闭后重置表单数据 */
const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(formData, {
    id: undefined,
    contractName: '',
    contractType: undefined,
    version: '',
    sourceCode: '',
    description: ''
  })
}

// ==================== 执行历史相关 ====================

/** 执行历史弹窗显示状态 */
const historyVisible = ref(false)
/** 执行历史列表数据 */
const historyList = ref([])
/** 执行历史加载状态 */
const historyLoading = ref(false)

/**
 * 查看合约执行历史
 * @param {Object} row - 当前行数据
 */
const handleViewHistory = async (row) => {
  historyVisible.value = true
  historyLoading.value = true
  try {
    const res = await request.get(`/blockchain/contract/history/${row.id}`)
    historyList.value = res.data?.list || res.data || []
  } catch (error) {
    console.error('获取执行历史失败：', error)
  } finally {
    historyLoading.value = false
  }
}

// ==================== 生命周期 ====================

/** 页面挂载后加载合约列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.contract-management {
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

/* 哈希/地址 code 样式 */
.hash-code {
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  color: #0d2137;
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  word-break: break-all;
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
