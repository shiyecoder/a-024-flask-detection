<template>
  <!-- 并发控制策略配置页面 -->
  <div class="strategy-container">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline>
        <!-- 策略名称搜索 -->
        <el-form-item label="策略名称">
          <el-input
            v-model="queryParams.strategyName"
            placeholder="请输入策略名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 策略类型下拉筛选 -->
        <el-form-item label="策略类型">
          <el-select
            v-model="queryParams.strategyType"
            placeholder="请选择策略类型"
            clearable
            style="min-width: 200px"
          >
            <el-option
              v-for="item in strategyTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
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
          <el-icon><Plus /></el-icon>新增策略
        </el-button>
      </div>

      <!-- 策略列表表格 -->
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="strategyName" label="策略名称" show-overflow-tooltip />
        <!-- 策略类型使用tag展示 -->
        <el-table-column prop="strategyType" label="策略类型">
          <template #default="{ row }">
            <el-tag :type="getStrategyTypeTag(row.strategyType)">
              {{ getStrategyTypeLabel(row.strategyType) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="maxConcurrency" label="最大并发数" />
        <el-table-column prop="lockTimeout" label="锁超时时间(秒)" />
        <!-- 优先级展示 -->
        <el-table-column prop="priority" label="优先级">
          <template #default="{ row }">
            <el-tag :type="getPriorityTag(row.priority)" effect="plain">
              {{ row.priority }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 状态使用tag展示：启用/禁用 -->
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '启用' : '禁用' }}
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
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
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

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
      >
        <!-- 策略名称 -->
        <el-form-item label="策略名称" prop="strategyName">
          <el-input v-model="form.strategyName" placeholder="请输入策略名称" />
        </el-form-item>
        <!-- 策略类型选择 -->
        <el-form-item label="策略类型" prop="strategyType">
          <el-select v-model="form.strategyType" placeholder="请选择策略类型" style="width: 100%">
            <el-option
              v-for="item in strategyTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <!-- 最大并发数 -->
        <el-form-item label="最大并发数" prop="maxConcurrency">
          <el-input-number v-model="form.maxConcurrency" :min="1" :max="10000" style="width: 100%" />
        </el-form-item>
        <!-- 锁超时时间 -->
        <el-form-item label="锁超时时间(秒)" prop="lockTimeout">
          <el-input-number v-model="form.lockTimeout" :min="1" :max="3600" style="width: 100%" />
        </el-form-item>
        <!-- 重试次数 -->
        <el-form-item label="重试次数" prop="retryCount">
          <el-input-number v-model="form.retryCount" :min="0" :max="100" style="width: 100%" />
        </el-form-item>
        <!-- 优先级选择 -->
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="form.priority" placeholder="请选择优先级" style="width: 100%">
            <el-option label="高" value="高" />
            <el-option label="中" value="中" />
            <el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <!-- 策略参数，JSON格式 -->
        <el-form-item label="策略参数" prop="strategyParams">
          <el-input
            v-model="form.strategyParams"
            type="textarea"
            :rows="4"
            placeholder="请输入策略参数（JSON格式）"
          />
        </el-form-item>
        <!-- 描述 -->
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入策略描述"
          />
        </el-form-item>
        <!-- 状态开关 -->
        <el-form-item label="状态" prop="status">
          <el-switch
            v-model="form.status"
            :active-value="1"
            :inactive-value="0"
            active-text="启用"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取 消</el-button>
        <el-button type="primary" @click="submitForm">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 并发控制策略配置页面
 * 功能：策略的增删改查，支持分页、搜索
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
  strategyName: '',
  strategyType: ''
})

/** 列表数据 */
const tableData = ref([])
/** 数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 策略类型选项 */
const strategyTypeOptions = [
  { label: '乐观锁', value: 'optimistic' },
  { label: '悲观锁', value: 'pessimistic' },
  { label: 'MVCC', value: 'mvcc' },
  { label: '时间戳排序', value: 'timestamp' },
  { label: '两阶段锁', value: '2pl' }
]

/** 获取策略列表数据 */
const getList = async () => {
  loading.value = true
  try {
    const res = await request.get('/concurrency/strategy/list', {
      params: {
        ...queryParams,
        lockType: queryParams.strategyType || ''
      }
    })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      strategyType: item.strategyType || item.lockType,
      lockTimeout: Math.floor((item.lockTimeout || item.timeout || 0) / 1000),
      priority: item.priority || (item.isDefault ? '高' : '中')
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取策略列表失败:', error)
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
  queryParams.strategyName = ''
  queryParams.strategyType = ''
  queryParams.page = 1
  getList()
}

// ==================== 策略类型与优先级标签样式 ====================

/** 根据策略类型获取tag类型 */
const getStrategyTypeTag = (type) => {
  const map = {
    optimistic: 'success',
    pessimistic: 'warning',
    mvcc: 'primary',
    timestamp: 'info',
    '2pl': 'danger'
  }
  return map[type] || 'info'
}

/** 根据策略类型获取显示文本 */
const getStrategyTypeLabel = (type) => {
  const map = { optimistic: '乐观锁', pessimistic: '悲观锁', mvcc: 'MVCC', timestamp: '时间戳排序', '2pl': '两阶段锁' }
  return map[type] || type || '未知'
}

/** 根据优先级获取tag类型 */
const getPriorityTag = (priority) => {
  const map = { '高': 'danger', '中': 'warning', '低': 'info' }
  return map[priority] || 'info'
}

// ==================== 新增/编辑弹窗相关 ====================

/** 弹窗可见性 */
const dialogVisible = ref(false)
/** 弹窗标题 */
const dialogTitle = ref('')
/** 表单引用 */
const formRef = ref(null)
/** 是否编辑模式 */
const isEdit = ref(false)

/** 表单数据 */
const form = reactive({
  id: null,
  strategyName: '',
  strategyType: '',
  maxConcurrency: 100,
  lockTimeout: 30,
  retryCount: 3,
  priority: '中',
  strategyParams: '',
  description: '',
  status: 1
})

/** 表单校验规则 */
const rules = {
  strategyName: [{ required: true, message: '请输入策略名称', trigger: 'blur' }],
  strategyType: [{ required: true, message: '请选择策略类型', trigger: 'change' }],
  maxConcurrency: [{ required: true, message: '请输入最大并发数', trigger: 'blur' }],
  lockTimeout: [{ required: true, message: '请输入锁超时时间', trigger: 'blur' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }]
}

/** 重置表单数据 */
const resetForm = () => {
  form.id = null
  form.strategyName = ''
  form.strategyType = ''
  form.maxConcurrency = 100
  form.lockTimeout = 30
  form.retryCount = 3
  form.priority = '中'
  form.strategyParams = ''
  form.description = ''
  form.status = 1
}

/** 打开新增弹窗 */
const handleAdd = () => {
  resetForm()
  isEdit.value = false
  dialogTitle.value = '新增策略'
  dialogVisible.value = true
}

/** 打开编辑弹窗 */
const handleEdit = (row) => {
  resetForm()
  isEdit.value = true
  dialogTitle.value = '编辑策略'
  // 填充表单数据
  Object.assign(form, {
    ...row,
    strategyType: row.strategyType || row.lockType,
    lockTimeout: row.lockTimeout || Math.floor((row.timeout || 0) / 1000)
  })
  dialogVisible.value = true
}

/** 提交表单（新增或编辑） */
const submitForm = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      if (isEdit.value) {
        // 编辑策略
        await request.put(`/concurrency/strategy/${form.id}`, {
          ...form,
          lockType: form.strategyType,
          timeout: (form.lockTimeout || 0) * 1000
        })
        ElMessage.success('修改成功')
      } else {
        // 新增策略
        await request.post('/concurrency/strategy', {
          ...form,
          lockType: form.strategyType,
          timeout: (form.lockTimeout || 0) * 1000
        })
        ElMessage.success('新增成功')
      }
      dialogVisible.value = false
      getList()
    } catch (error) {
      console.error('提交失败:', error)
    }
  })
}

/** 删除策略 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确定要删除策略「${row.strategyName}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/concurrency/strategy/${row.id}`)
      ElMessage.success('删除成功')
      getList()
    } catch (error) {
      console.error('删除失败:', error)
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
.strategy-container {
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
