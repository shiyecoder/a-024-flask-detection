<!--
  区块浏览页面
  功能：查看区块信息（只读），支持按区块哈希和高度区间搜索，可查看区块详情及交易列表
  配色：深蓝 #0d2137 + 青色 #00bcd4
-->
<template>
  <div class="block-browser">
    <!-- 搜索条件区域 -->
    <el-card class="search-card" shadow="hover">
      <el-form :model="queryParams" inline class="search-form">
        <!-- 区块哈希搜索 -->
        <el-form-item label="区块哈希">
          <el-input
            v-model="queryParams.blockHash"
            placeholder="请输入区块哈希"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <!-- 区块高度区间：最小高度 -->
        <el-form-item label="区块高度">
          <div style="display: flex; align-items: center; gap: 8px;">
            <el-input-number
              v-model="queryParams.minHeight"
              :min="0"
              placeholder="最小高度"
              controls-position="right"
              style="width: 160px"
            />
            <span>至</span>
            <el-input-number
              v-model="queryParams.maxHeight"
              :min="0"
              placeholder="最大高度"
              controls-position="right"
              style="width: 160px"
            />
          </div>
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
      <!-- 区块列表表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
        @row-click="handleRowClick"
        row-class-name="clickable-row"
      >
        <!-- 区块高度 -->
        <el-table-column prop="blockHeight" label="区块高度" align="center" />
        <!-- 区块哈希：使用 code 样式，过长截断 hover 显示完整 -->
        <el-table-column label="区块哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.blockHash }}</code>
          </template>
        </el-table-column>
        <!-- 前一区块哈希 -->
        <el-table-column label="前一区块哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.prevHash }}</code>
          </template>
        </el-table-column>
        <!-- Merkle根 -->
        <el-table-column label="Merkle根" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.merkleRoot }}</code>
          </template>
        </el-table-column>
        <!-- 时间戳 -->
        <el-table-column label="时间戳" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.timestamp) }}
          </template>
        </el-table-column>
        <!-- 交易数 -->
        <el-table-column prop="txCount" label="交易数" align="center" />
        <!-- 区块大小 -->
        <el-table-column label="区块大小" align="center">
          <template #default="{ row }">
            {{ row.blockSize ? row.blockSize + ' bytes' : '--' }}
          </template>
        </el-table-column>
        <!-- 矿工 -->
        <el-table-column prop="miner" label="矿工" show-overflow-tooltip />
        <!-- 难度值 -->
        <el-table-column prop="difficulty" label="难度值" align="center" />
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

    <!-- 区块详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="区块详情"
      width="900px"
      destroy-on-close
    >
      <!-- 区块头信息 -->
      <el-descriptions title="区块头信息" :column="2" border>
        <el-descriptions-item label="区块高度">{{ detailData.blockHeight }}</el-descriptions-item>
        <el-descriptions-item label="交易数">{{ detailData.txCount }}</el-descriptions-item>
        <el-descriptions-item label="区块哈希" :span="2">
          <code class="hash-code">{{ detailData.blockHash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="前一区块哈希" :span="2">
          <code class="hash-code">{{ detailData.prevHash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="Merkle根" :span="2">
          <code class="hash-code">{{ detailData.merkleRoot }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="时间戳">{{ formatTime(detailData.timestamp) }}</el-descriptions-item>
        <el-descriptions-item label="区块大小">{{ detailData.blockSize ? detailData.blockSize + ' bytes' : '--' }}</el-descriptions-item>
        <el-descriptions-item label="矿工">{{ detailData.miner }}</el-descriptions-item>
        <el-descriptions-item label="难度值">{{ detailData.difficulty }}</el-descriptions-item>
        <el-descriptions-item label="Nonce">{{ detailData.nonce }}</el-descriptions-item>
        <el-descriptions-item label="版本">{{ detailData.version }}</el-descriptions-item>
      </el-descriptions>

      <!-- 该区块下的交易列表 -->
      <div class="detail-tx-title">交易列表</div>
      <el-table
        :data="detailData.transactions || []"
        stripe
        border
        style="width: 100%"
        max-height="300"
      >
        <el-table-column label="交易哈希" show-overflow-tooltip>
          <template #default="{ row }">
            <code class="hash-code">{{ row.txHash }}</code>
          </template>
        </el-table-column>
        <el-table-column prop="from" label="发起方" show-overflow-tooltip />
        <el-table-column prop="to" label="接收方" show-overflow-tooltip />
        <el-table-column prop="amount" label="金额" align="center" />
        <el-table-column prop="gasUsed" label="Gas费" align="center" />
        <el-table-column label="状态" align="center">
          <template #default="{ row }">
            <el-tag :type="txStatusTagType(row.status)">
              {{ txStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="交易时间" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatTime(row.txTime) }}
          </template>
        </el-table-column>
      </el-table>

      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button @click="detailVisible = false">关 闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 区块浏览页面逻辑
 * 包含区块列表查询、区块详情（含交易列表）查看功能
 */
import { ref, reactive, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

// ==================== 交易状态映射 ====================

/**
 * 获取交易状态标签文本
 * @param {string} status - 交易状态值
 * @returns {string} 交易状态中文名称
 */
const txStatusLabel = (status) => {
  const map = { pending: '待确认', confirmed: '已确认', failed: '已失败', rollback: '已回滚' }
  return map[status] || status
}

/**
 * 获取交易状态 tag 颜色类型
 * @param {string} status - 交易状态值
 * @returns {string} Element Plus tag type
 */
const txStatusTagType = (status) => {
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

/** 查询参数 */
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  blockHash: '',
  minHeight: undefined,
  maxHeight: undefined
})

/**
 * 获取区块列表数据
 * 调用后端分页查询接口
 */
const fetchList = async () => {
  loading.value = true
  try {
    const res = await request.get('/blockchain/block/list', { params: queryParams })
    tableData.value = (res.data?.list || []).map((item) => ({
      ...item,
      txCount: item.txCount ?? item.transactionCount ?? 0,
      miner: item.miner ?? item.minerNode ?? '--',
      difficulty: item.difficulty ?? item.nonce ?? '--'
    }))
    total.value = res.data?.total || 0
  } catch (error) {
    console.error('获取区块列表失败：', error)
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
  queryParams.blockHash = ''
  queryParams.minHeight = undefined
  queryParams.maxHeight = undefined
  queryParams.page = 1
  fetchList()
}

// ==================== 详情弹窗相关 ====================

/** 详情弹窗显示状态 */
const detailVisible = ref(false)
/** 详情数据 */
const detailData = ref({})

/**
 * 点击表格行查看区块详情
 * @param {Object} row - 当前行数据
 */
const handleRowClick = async (row) => {
  try {
    const res = await request.get(`/blockchain/block/${row.id}`)
    const data = res.data || {}
    detailData.value = {
      ...data,
      txCount: data.txCount ?? data.transactionCount ?? 0,
      miner: data.miner ?? data.minerNode ?? '--',
      difficulty: data.difficulty ?? data.nonce ?? '--',
      transactions: (data.transactions || []).map((tx) => ({
        ...tx,
        from: tx.from || tx.fromAddress,
        to: tx.to || tx.toAddress,
        amount: tx.amount ?? tx.data ?? '--',
        txTime: tx.txTime || tx.createTime
      }))
    }
    detailVisible.value = true
  } catch (error) {
    console.error('获取区块详情失败：', error)
  }
}

// ==================== 生命周期 ====================

/** 页面挂载后加载区块列表 */
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
/* 页面容器 */
.block-browser {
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

/* 可点击行样式 */
:deep(.clickable-row) {
  cursor: pointer;
}
:deep(.clickable-row:hover > td) {
  background-color: rgba(0, 188, 212, 0.06) !important;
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

/* 详情弹窗中交易列表标题 */
.detail-tx-title {
  font-size: 16px;
  font-weight: bold;
  color: #0d2137;
  margin: 20px 0 12px;
  padding-left: 8px;
  border-left: 3px solid #00bcd4;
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
