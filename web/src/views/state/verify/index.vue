<template>
  <!-- 状态验证页面 -->
  <div class="verify-container">
    <!-- 上部：验证操作区域 -->
    <el-card class="verify-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>执行状态验证</span>
        </div>
      </template>
      <el-form :model="verifyForm" :rules="verifyRules" ref="verifyFormRef" label-width="120px">
        <!-- 选择验证类型 -->
        <el-form-item label="验证类型" prop="verifyType">
          <el-select
            v-model="verifyForm.verifyType"
            placeholder="请选择验证类型"
            style="min-width: 200px"
          >
            <el-option label="区块链完整性" value="区块链完整性" />
            <el-option label="状态一致性" value="状态一致性" />
            <el-option label="Merkle树验证" value="Merkle树验证" />
            <el-option label="交易验证" value="交易验证" />
          </el-select>
        </el-form-item>
        <!-- 验证参数输入（如区块范围、哈希值等） -->
        <el-form-item label="验证参数" prop="params">
          <el-input
            v-model="verifyForm.params"
            type="textarea"
            :rows="4"
            placeholder="请输入验证参数（如区块范围、哈希值等，JSON格式）"
          />
        </el-form-item>
        <!-- 执行验证按钮 -->
        <el-form-item>
          <el-button type="primary" :loading="verifying" @click="handleVerify">
            <el-icon><Check /></el-icon>执行验证
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 验证结果展示区域 -->
    <el-card v-if="verifyResult" class="result-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>验证结果</span>
        </div>
      </template>

      <!-- 验证结果概要，使用el-result组件 -->
      <el-result
        :icon="verifyResult.passed ? 'success' : 'error'"
        :title="verifyResult.passed ? '验证通过' : '验证失败'"
        :sub-title="verifyResult.summary || ''"
      />

      <!-- 验证详情列表：每一项验证项目的结果 -->
      <div class="verify-details" v-if="verifyResult.details && verifyResult.details.length > 0">
        <h4>验证详情</h4>
        <el-table :data="verifyResult.details" stripe border style="width: 100%">
          <el-table-column prop="item" label="验证项目" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <!-- 验证结果，使用✓和✗标识 -->
          <el-table-column label="结果" align="center">
            <template #default="{ row }">
              <span :class="row.passed ? 'check-pass' : 'check-fail'">
                {{ row.passed ? '✓' : '✗' }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="message" label="说明" show-overflow-tooltip />
        </el-table>
      </div>
    </el-card>

    <!-- 验证历史表格 -->
    <el-card class="history-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>验证历史</span>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="historyData"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="verifyType" label="验证类型">
          <template #default="{ row }">
            <el-tag :type="getVerifyTypeTag(row.verifyType)">
              {{ row.verifyType }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 验证结果tag -->
        <el-table-column prop="passed" label="验证结果">
          <template #default="{ row }">
            <el-tag :type="row.passed ? 'success' : 'danger'">
              {{ row.passed ? '通过' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="summary" label="结果摘要" show-overflow-tooltip />
        <el-table-column prop="operator" label="操作人" />
        <!-- 验证时间格式化 -->
        <el-table-column prop="createTime" label="验证时间">
          <template #default="{ row }">
            {{ formatTime(row.createTime) }}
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
          @size-change="getHistory"
          @current-change="getHistory"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
/**
 * 状态验证页面
 * 功能：执行不同类型的状态验证，展示验证结果，查看验证历史
 * 验证类型：区块链完整性、状态一致性、Merkle树验证、交易验证
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Check } from '@element-plus/icons-vue'
import { formatTime } from '@/utils/time'
import request from '@/utils/request'

// ==================== 验证操作相关 ====================

/** 验证表单引用 */
const verifyFormRef = ref(null)
/** 正在验证中标识 */
const verifying = ref(false)

/** 验证表单数据 */
const verifyForm = reactive({
  verifyType: '',
  params: ''
})

/** 验证表单校验规则 */
const verifyRules = {
  verifyType: [{ required: true, message: '请选择验证类型', trigger: 'change' }]
}

/** 验证结果对象 */
const verifyResult = ref(null)

/** 执行验证操作 */
const handleVerify = async () => {
  if (!verifyFormRef.value) return
  await verifyFormRef.value.validate(async (valid) => {
    if (!valid) return
    verifying.value = true
    verifyResult.value = null
    try {
      // 构建请求参数
      const requestData = {
        verifyType: verifyForm.verifyType,
        params: verifyForm.params
      }
      const res = await request.post('/state/verify/batch', requestData)
        verifyResult.value = res.data || { passed: true, summary: '验证完成', details: [] }
      ElMessage.success('验证执行完成')
      // 刷新验证历史
      getHistory()
    } catch (error) {
      console.error('验证执行失败:', error)
      ElMessage.error('验证执行失败')
    } finally {
      verifying.value = false
    }
  })
}

// ==================== 验证历史相关 ====================

/** 历史查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10
})

/** 验证历史列表数据 */
const historyData = ref([])
/** 历史数据总数 */
const total = ref(0)
/** 加载状态 */
const loading = ref(false)

/** 获取验证历史列表 */
const getHistory = async () => {
  loading.value = true
  try {
    const res = await request.get('/state/verify/list', { params: queryParams })
    historyData.value = res.data?.list || []
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取验证历史失败:', error)
  } finally {
    loading.value = false
  }
}

// ==================== 工具函数 ====================

/** 根据验证类型获取tag类型 */
const getVerifyTypeTag = (type) => {
  const map = {
    '区块链完整性': 'primary',
    '状态一致性': 'success',
    'Merkle树验证': 'warning',
    '交易验证': 'info'
  }
  return map[type] || 'info'
}

// ==================== 生命周期 ====================

/** 页面加载时获取验证历史 */
onMounted(() => {
  getHistory()
})
</script>

<style scoped>
/* 页面容器 */
.verify-container {
  padding: 20px;
}

/* 验证操作卡片 */
.verify-card {
  margin-bottom: 16px;
}
.verify-card :deep(.el-card__header) {
  background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 100%);
  color: #00bcd4;
  font-weight: bold;
}

/* 卡片头部样式 */
.card-header {
  display: flex;
  align-items: center;
  font-size: 16px;
}

/* 验证结果卡片 */
.result-card {
  margin-bottom: 16px;
}
.result-card :deep(.el-card__header) {
  background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 100%);
  color: #00bcd4;
  font-weight: bold;
}

/* 验证详情区域 */
.verify-details {
  margin-top: 20px;
}
.verify-details h4 {
  margin-bottom: 12px;
  color: #0d2137;
  font-size: 15px;
}

/* 验证通过标识 ✓ */
.check-pass {
  color: #67c23a;
  font-size: 20px;
  font-weight: bold;
}

/* 验证失败标识 ✗ */
.check-fail {
  color: #f56c6c;
  font-size: 20px;
  font-weight: bold;
}

/* 验证历史卡片 */
.history-card :deep(.el-card__header) {
  background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 100%);
  color: #00bcd4;
  font-weight: bold;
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
