<template>
  <!-- 安全告警页面 -->
  <div class="alert-container">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline>
        <!-- 告警级别下拉筛选 -->
        <el-form-item label="告警级别">
          <el-select
            v-model="queryParams.alertLevel"
            placeholder="请选择告警级别"
            clearable
            style="min-width: 200px"
          >
            <el-option label="严重" value="严重" />
            <el-option label="高" value="高" />
            <el-option label="中" value="中" />
            <el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <!-- 告警类型下拉筛选 -->
        <el-form-item label="告警类型">
          <el-select
            v-model="queryParams.alertType"
            placeholder="请选择告警类型"
            clearable
            style="min-width: 200px"
          >
            <el-option label="异常访问" value="异常访问" />
            <el-option label="数据篡改" value="数据篡改" />
            <el-option label="共识异常" value="共识异常" />
            <el-option label="性能告警" value="性能告警" />
            <el-option label="合约异常" value="合约异常" />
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
            <el-option label="未处理" value="未处理" />
            <el-option label="处理中" value="处理中" />
            <el-option label="已处理" value="已处理" />
            <el-option label="已忽略" value="已忽略" />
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

    <!-- 告警列表表格 -->
    <el-card class="table-card" shadow="hover">
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        border
        style="width: 100%"
      >
        <!-- 告警级别tag：严重红/高橙/中黄/低蓝 -->
        <el-table-column prop="alertLevel" label="告警级别">
          <template #default="{ row }">
            <el-tag :type="getAlertLevelTag(row.alertLevel)" effect="dark">
              {{ row.alertLevel }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="alertType" label="告警类型" />
        <el-table-column prop="alertTitle" label="告警标题" show-overflow-tooltip />
        <el-table-column prop="alertDescription" label="告警描述" show-overflow-tooltip />
        <el-table-column prop="source" label="来源" />
        <!-- 状态tag -->
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 发生时间格式化 -->
        <el-table-column prop="occurTime" label="发生时间">
          <template #default="{ row }">
            {{ formatTime(row.occurTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <!-- 只有未处理和处理中的告警才显示处理按钮 -->
            <el-button
              v-if="row.status === '未处理' || row.status === '处理中'"
              type="warning"
              link
              @click="handleAlert(row)"
            >
              处理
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

    <!-- 告警详情弹窗 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="告警详情"
      width="650px"
      destroy-on-close
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="告警级别">
          <el-tag :type="getAlertLevelTag(detailData.alertLevel)" effect="dark">
            {{ detailData.alertLevel }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="告警类型">{{ detailData.alertType }}</el-descriptions-item>
        <el-descriptions-item label="告警标题" :span="2">{{ detailData.alertTitle }}</el-descriptions-item>
        <el-descriptions-item label="告警描述" :span="2">{{ detailData.alertDescription }}</el-descriptions-item>
        <el-descriptions-item label="来源">{{ detailData.source }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusTag(detailData.status)">{{ detailData.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发生时间" :span="2">
          {{ formatTime(detailData.occurTime) }}
        </el-descriptions-item>
        <!-- 处理信息（如果已处理） -->
        <el-descriptions-item v-if="detailData.handleType" label="处理方式">
          {{ detailData.handleType }}
        </el-descriptions-item>
        <el-descriptions-item v-if="detailData.handleNote" label="处理说明" :span="2">
          {{ detailData.handleNote }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 处理告警弹窗 -->
    <el-dialog
      v-model="handleDialogVisible"
      title="处理告警"
      width="500px"
      destroy-on-close
    >
      <el-form
        ref="handleFormRef"
        :model="handleForm"
        :rules="handleRules"
        label-width="100px"
      >
        <!-- 处理方式选择 -->
        <el-form-item label="处理方式" prop="handleType">
          <el-select v-model="handleForm.handleType" placeholder="请选择处理方式" style="width: 100%">
            <el-option label="确认处理" value="确认处理" />
            <el-option label="忽略" value="忽略" />
            <el-option label="转交" value="转交" />
          </el-select>
        </el-form-item>
        <!-- 处理说明 -->
        <el-form-item label="处理说明" prop="handleNote">
          <el-input
            v-model="handleForm.handleNote"
            type="textarea"
            :rows="4"
            placeholder="请输入处理说明"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogVisible = false">取 消</el-button>
        <el-button type="primary" @click="submitHandle">确 定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 安全告警页面
 * 功能：查看安全告警列表、查看详情、处理告警，支持分页、多条件搜索
 * 处理方式：确认处理 / 忽略 / 转交
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { formatTime } from '@/utils/time'
import request from '@/utils/request'

// ==================== 搜索与列表相关 ====================

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  alertLevel: '',
  alertType: '',
  status: ''
})

/** 列表数据 */
const tableData = ref([])
/** 数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 获取告警列表数据 */
const getList = async () => {
  loading.value = true
  try {
    const res = await request.get('/audit/alert/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      alertLevel: item.alertLevel,
      alertTitle: item.alertTitle || item.title,
      alertDescription: item.alertDescription || item.content,
      status: item.status || (item.isHandled === 1 ? '已处理' : '未处理'),
      occurTime: item.occurTime || item.createTime,
      handleType: item.handleType || (item.isHandled === 1 ? '确认处理' : ''),
      handleNote: item.handleNote || item.handleResult
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取告警列表失败:', error)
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
  queryParams.alertLevel = ''
  queryParams.alertType = ''
  queryParams.status = ''
  queryParams.page = 1
  getList()
}

// ==================== 标签样式工具函数 ====================

/** 根据告警级别获取tag类型：严重红/高橙/中黄/低蓝 */
const getAlertLevelTag = (level) => {
  const map = {
    '严重': 'danger',
    '高': 'warning',
    '中': '',
    '低': 'primary',
    critical: 'danger',
    warning: 'warning',
    info: 'primary'
  }
  return map[level] || 'info'
}

/** 根据状态获取tag类型 */
const getStatusTag = (status) => {
  const map = {
    '未处理': 'danger',
    '处理中': 'warning',
    '已处理': 'success',
    '已忽略': 'info'
  }
  return map[status] || 'info'
}

// ==================== 告警详情弹窗 ====================

/** 详情弹窗可见性 */
const detailDialogVisible = ref(false)
/** 详情数据 */
const detailData = ref({})

/** 查看告警详情 */
const handleDetail = (row) => {
  detailData.value = { ...row }
  detailDialogVisible.value = true
}

// ==================== 处理告警弹窗 ====================

/** 处理弹窗可见性 */
const handleDialogVisible = ref(false)
/** 处理表单引用 */
const handleFormRef = ref(null)
/** 当前处理的告警ID */
const currentAlertId = ref(null)

/** 处理表单数据 */
const handleForm = reactive({
  handleType: '',
  handleNote: ''
})

/** 处理表单校验规则 */
const handleRules = {
  handleType: [{ required: true, message: '请选择处理方式', trigger: 'change' }],
  handleNote: [{ required: true, message: '请输入处理说明', trigger: 'blur' }]
}

/** 打开处理告警弹窗 */
const handleAlert = (row) => {
  currentAlertId.value = row.id
  handleForm.handleType = ''
  handleForm.handleNote = ''
  handleDialogVisible.value = true
}

/** 提交处理告警 */
const submitHandle = async () => {
  if (!handleFormRef.value) return
  await handleFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await request.put(`/audit/alert/handle/${currentAlertId.value}`, {
        handleType: handleForm.handleType,
        handleNote: handleForm.handleNote
      })
      ElMessage.success('告警处理成功')
      handleDialogVisible.value = false
      getList()
    } catch (error) {
      console.error('处理告警失败:', error)
    }
  })
}

// ==================== 生命周期 ====================

/** 页面加载时获取列表 */
onMounted(() => {
  getList()
})
</script>

<style scoped>
/* 页面容器 */
.alert-container {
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
