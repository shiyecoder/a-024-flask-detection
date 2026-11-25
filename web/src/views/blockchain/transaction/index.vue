<!--
  交易记录页面
  功能：交易记录的列表查看（只读）、交易详情查看
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="transaction-list">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 交易哈希搜索 -->
        <el-form-item label="交易哈希">
          <el-input
            v-model="queryParams.txHash"
            placeholder="请输入交易哈希"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 交易类型下拉筛选 -->
        <el-form-item label="交易类型">
          <el-select
            v-model="queryParams.txType"
            placeholder="全部"
            clearable
            style="min-width: 200px"
          >
            <el-option label="普通交易" value="normal" />
            <el-option label="合约调用" value="contract_call" />
            <el-option label="状态更新" value="state_update" />
            <el-option label="跨链交易" value="cross_chain" />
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
            <el-option label="待确认" value="pending" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="已失败" value="failed" />
            <el-option label="已回滚" value="rollback" />
          </el-select>
        </el-form-item>
        <!-- 时间范围选择器 -->
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="timeRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            value-format="YYYY-MM-DD HH:mm:ss"
            style="min-width: 360px"
            @change="handleTimeChange"
          />
        </el-form-item>
        <!-- 搜索与重置按钮 -->
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据表格区域 -->
    <el-card class="table-card" shadow="hover">
      <!-- 交易记录列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <!-- 交易哈希：使用 code 样式截断 -->
        <el-table-column label="交易哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.txHash }}</code>
          </template>
        </el-table-column>
        <!-- 交易类型 tag -->
        <el-table-column label="交易类型" align="center">
          <template #default="{ row }">
            <el-tag :type="txTypeTagType(row.txType)">
              {{ txTypeLabel(row.txType) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 发起方 -->
        <el-table-column prop="from" label="发起方" show-overflow-tooltip />
        <!-- 接收方 -->
        <el-table-column prop="to" label="接收方" show-overflow-tooltip />
        <!-- 金额/Gas费 -->
        <el-table-column label="金额/Gas费" align="center">
          <template #default="{ row }">
            <span>{{ row.amount ?? '--' }}</span>
            <span v-if="row.gasFee" class="gas-fee"> / {{ row.gasFee }}</span>
          </template>
        </el-table-column>
        <!-- 区块高度 -->
        <el-table-column prop="blockHeight" label="区块高度" align="center" />
        <!-- 确认数 -->
        <el-table-column prop="confirmations" label="确认数" align="center" />
        <!-- 状态 tag -->
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 交易时间 -->
        <el-table-column label="交易时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.txTime) }}
          </template>
        </el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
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

    <!-- 交易详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="交易详情"
      width="720px"
      destroy-on-close
    >
      <!-- 使用 el-descriptions 展示完整交易信息 -->
      <el-descriptions :column="2" border>
        <el-descriptions-item label="交易哈希" :span="2">
          <code class="hash-code">{{ detailData.txHash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="交易类型">
          <el-tag :type="txTypeTagType(detailData.txType)">
            {{ txTypeLabel(detailData.txType) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusTagType(detailData.status)">
            {{ statusLabel(detailData.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发起方">{{ detailData.from }}</el-descriptions-item>
        <el-descriptions-item label="接收方">{{ detailData.to }}</el-descriptions-item>
        <el-descriptions-item label="金额">{{ detailData.amount ?? '--' }}</el-descriptions-item>
        <el-descriptions-item label="Gas费">{{ detailData.gasFee ?? '--' }}</el-descriptions-item>
        <el-descriptions-item label="区块高度">{{ detailData.blockHeight }}</el-descriptions-item>
        <el-descriptions-item label="确认数">{{ detailData.confirmations }}</el-descriptions-item>
        <el-descriptions-item label="区块哈希" :span="2">
          <code class="hash-code">{{ detailData.blockHash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="Nonce">{{ detailData.nonce }}</el-descriptions-item>
        <el-descriptions-item label="Gas限制">{{ detailData.gasLimit }}</el-descriptions-item>
        <el-descriptions-item label="交易时间" :span="2">{{ formatTime(detailData.txTime) }}</el-descriptions-item>
        <el-descriptions-item label="输入数据" :span="2">
          <code class="hash-code input-data">{{ detailData.inputData || '--' }}</code>
        </el-descriptions-item>
      </el-descriptions>

      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="detailVisible = false">关 闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 交易记录页面逻辑
 * 包含交易列表查询（分页、多条件筛选）、交易详情查看功能
 */
import { ref, reactive, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 交易类型与状态映射 ====================

/**
 * 获取交易类型标签文本
 * @param {string} type - 交易类型值
 * @returns {string} 交易类型中文名称
 */
const txTypeLabel = (type) => {
  const map = {
    normal: '普通交易',
    contract_call: '合约调用',
    state_update: '状态更新',
    cross_chain: '跨链交易',
    transfer: '普通交易',
    contract: '合约调用'
  }
  return map[type] || type
}

/**
 * 获取交易类型 tag 颜色类型
 * @param {string} type - 交易类型值
 * @returns {string} Element Plus tag type
 */
const txTypeTagType = (type) => {
  const map = { normal: '', contract_call: 'success', state_update: 'warning', cross_chain: 'danger' }
  return map[type] || 'info'
}

/**
 * 获取交易状态标签文本
 * @param {string} status - 状态值
 * @returns {string} 状态中文名称
 */
const statusLabel = (status) => {
  const map = { pending: '待确认', confirmed: '已确认', failed: '已失败', rollback: '已回滚', success: '已确认' }
  return map[status] || status
}

/**
 * 获取交易状态 tag 颜色类型
 * @param {string} status - 状态值
 * @returns {string} Element Plus tag type
 */
const statusTagType = (status) => {
  const map = { pending: 'warning', confirmed: 'success', failed: 'danger', rollback: 'info' }
  return map[status] || 'info'
}

// ==================== 列表相关 ====================

/** 表格数据 */
const tableData = ref([])
/** 数据总量（分页） */
const total = ref(0)
/** 列表加载状态 */
const loading = ref(false)
/** 时间范围选择器绑定值 */
const timeRange = ref(null)

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  txHash: '',
  txType: undefined,
  status: undefined,
  startTime: '',
  endTime: ''
})

/**
 * 时间范围变化处理
 * 将时间范围选择器的值拆分为开始时间和结束时间
 * @param {Array|null} val - 时间范围数组 [startTime, endTime]
 */
const handleTimeChange = (val) => {
  if (val && val.length === 2) {
    queryParams.startTime = val[0]
    queryParams.endTime = val[1]
  } else {
    queryParams.startTime = ''
    queryParams.endTime = ''
  }
}

/**
 * 获取交易记录列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/blockchain/transaction/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      from: item.from || item.fromAddress || '--',
      to: item.to || item.toAddress || '--',
      amount: item.amount ?? '--',
      gasFee: item.gasFee ?? item.gasUsed ?? '--',
      blockHeight: item.blockHeight ?? item.blockId ?? '--',
      confirmations: item.confirmations ?? (item.status === 'success' || item.status === 'confirmed' ? 1 : 0),
      txTime: item.txTime || item.createTime,
      blockHash: item.blockHash || '--',
      inputData: item.inputData || item.data || '--',
      gasLimit: item.gasLimit || '--'
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取交易记录列表失败：', error)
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
  queryParams.txHash = ''
  queryParams.txType = undefined
  queryParams.status = undefined
  queryParams.startTime = ''
  queryParams.endTime = ''
  timeRange.value = null
  queryParams.page = 1
  fetchList()
}

// ==================== 详情弹窗相关 ====================

/** 详情弹窗显示状态 */
const detailVisible = ref(false)
/** 详情数据 */
const detailData = ref({})

/**
 * 查看交易详情
 * 将当前行数据展示到详情弹窗中
 * @param {Object} row - 当前行数据
 */
const handleDetail = (row) => {
  detailData.value = { ...row }
  detailVisible.value = true
}

// ==================== 生命周期 ====================

/** 页面挂载后加载交易记录列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.transaction-list {
  padding: 16px;
}

/* 搜索卡片 */
.search-card {
  margin-bottom: 16px;
}
.search-card :deep(.el-card__body) {
  padding-bottom: 2px;
}

/* 分页容器 */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 哈希值 code 样式 */
.hash-code {
  font-family: 'Courier New', Courier, monospace;
  font-size: 12px;
  color: #0d2137;
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  word-break: break-all;
  max-width: 200px;
  display: inline-block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  vertical-align: middle;
}

/* 详情弹窗中输入数据样式 */
.input-data {
  max-width: 100%;
  white-space: pre-wrap;
  word-break: break-all;
}

/* Gas费文本样式 */
.gas-fee {
  color: #909399;
  font-size: 12px;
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

/* 描述列表标题颜色 */
:deep(.el-descriptions__title) {
  color: #0d2137;
}
</style>
