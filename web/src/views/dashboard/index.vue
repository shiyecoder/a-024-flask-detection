<!--
  系统首页仪表盘
  包含7个ECharts图表：
  1. 任务趋势折线图
  2. 任务状态饼图
  3. 节点状态柱状图
  4. 区块生成面积图
  5. 并发量仪表盘
  6. 资源使用雷达图
  7. 交易成功率环形图
-->
<template>
  <div class="dashboard-container">
    <!-- 统计卡片区域 -->
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6" v-for="(card, index) in statCards" :key="index">
        <div class="stat-card" :style="{ borderTopColor: card.color }">
          <div class="stat-info">
            <div class="stat-label">{{ card.label }}</div>
            <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
            <div class="stat-desc">{{ card.desc }}</div>
          </div>
          <div class="stat-icon" :style="{ backgroundColor: card.color + '15', color: card.color }">
            <el-icon :size="28"><component :is="card.icon" /></el-icon>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 第一行图表：任务趋势 + 任务状态 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="16">
        <div class="chart-card">
          <div class="chart-title">任务趋势分析</div>
          <div ref="taskTrendRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">任务状态分布</div>
          <div ref="taskStatusRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 第二行图表：节点状态 + 区块生成 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <div class="chart-card">
          <div class="chart-title">区块链节点状态</div>
          <div ref="nodeStatusRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="chart-card">
          <div class="chart-title">区块生成趋势</div>
          <div ref="blockTrendRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>

    <!-- 第三行图表：并发仪表盘 + 资源雷达 + 交易环形 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">当前并发量</div>
          <div ref="concurrencyGaugeRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">资源使用情况</div>
          <div ref="resourceRadarRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">交易成功率</div>
          <div ref="txSuccessRef" class="chart-box"></div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
/**
 * Dashboard仪表盘
 * 展示系统概览统计数据和七个图表
 */
import { ref, onMounted, onUnmounted, reactive } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

// ===== 统计卡片数据 =====
const statCards = ref([
  { label: '任务总数', value: '0', desc: '今日新增 0', icon: 'List', color: '#00bcd4' },
  { label: '区块链节点', value: '0', desc: '在线 0', icon: 'Monitor', color: '#4caf50' },
  { label: '交易记录', value: '0', desc: '待确认 0', icon: 'Switch', color: '#ff9800' },
  { label: '安全告警', value: '0', desc: '未处理 0', icon: 'Warning', color: '#f44336' }
])

// ===== 图表DOM引用 =====
const taskTrendRef = ref(null)
const taskStatusRef = ref(null)
const nodeStatusRef = ref(null)
const blockTrendRef = ref(null)
const concurrencyGaugeRef = ref(null)
const resourceRadarRef = ref(null)
const txSuccessRef = ref(null)

// 图表实例
let charts = []

// 通用主题配色
const themeColors = ['#00bcd4', '#0097a7', '#4caf50', '#ff9800', '#f44336', '#3f51b5', '#9c27b0']

/**
 * 初始化任务趋势折线图
 */
const initTaskTrend = (data) => {
  const chart = echarts.init(taskTrendRef.value)
  charts.push(chart)
  const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['新建任务', '完成任务', '失败任务'], top: 5 },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: data?.days || days, boundaryGap: false },
    yAxis: { type: 'value' },
    series: [
      {
        name: '新建任务', type: 'line', smooth: true,
        data: data?.created || [12, 18, 15, 22, 28, 14, 20],
        lineStyle: { color: '#00bcd4' },
        itemStyle: { color: '#00bcd4' },
        areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0,188,212,0.3)' },
          { offset: 1, color: 'rgba(0,188,212,0.05)' }
        ])}
      },
      {
        name: '完成任务', type: 'line', smooth: true,
        data: data?.completed || [10, 15, 12, 20, 25, 12, 18],
        lineStyle: { color: '#4caf50' },
        itemStyle: { color: '#4caf50' }
      },
      {
        name: '失败任务', type: 'line', smooth: true,
        data: data?.failed || [2, 3, 3, 2, 3, 2, 2],
        lineStyle: { color: '#f44336' },
        itemStyle: { color: '#f44336' }
      }
    ]
  })
}

/**
 * 初始化任务状态饼图
 */
const initTaskStatus = (data) => {
  const chart = echarts.init(taskStatusRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', right: 10, top: 'center' },
    series: [{
      type: 'pie', radius: ['40%', '70%'],
      center: ['40%', '50%'],
      avoidLabelOverlap: false,
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold' }
      },
      data: data?.statusList || [
        { value: 35, name: '运行中', itemStyle: { color: '#00bcd4' } },
        { value: 48, name: '已完成', itemStyle: { color: '#4caf50' } },
        { value: 12, name: '待处理', itemStyle: { color: '#ff9800' } },
        { value: 8, name: '已失败', itemStyle: { color: '#f44336' } },
        { value: 5, name: '已暂停', itemStyle: { color: '#9e9e9e' } }
      ]
    }]
  })
}

/**
 * 初始化节点状态柱状图
 */
const initNodeStatus = (data) => {
  const chart = echarts.init(nodeStatusRef.value)
  charts.push(chart)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data?.nodes || ['节点A', '节点B', '节点C', '节点D', '节点E', '节点F', '节点G', '节点H']
    },
    yAxis: { type: 'value', name: 'TPS' },
    series: [
      {
        name: '当前TPS', type: 'bar', barWidth: '40%',
        data: data?.tps || [1200, 980, 1450, 860, 1100, 1320, 750, 1050],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#00bcd4' },
            { offset: 1, color: '#0097a7' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  })
}

/**
 * 初始化区块生成面积图
 */
const initBlockTrend = (data) => {
  const chart = echarts.init(blockTrendRef.value)
  charts.push(chart)
  const hours = Array.from({ length: 24 }, (_, i) => i + ':00')
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: data?.hours || hours, boundaryGap: false },
    yAxis: { type: 'value', name: '区块数' },
    series: [{
      name: '区块生成', type: 'line', smooth: true,
      data: data?.blocks || [5, 8, 12, 6, 15, 18, 22, 28, 35, 42, 38, 30, 45, 50, 48, 55, 60, 52, 45, 38, 28, 20, 12, 8],
      lineStyle: { color: '#0097a7', width: 2 },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0, 151, 167, 0.4)' },
          { offset: 1, color: 'rgba(0, 151, 167, 0.05)' }
        ])
      },
      itemStyle: { color: '#0097a7' }
    }]
  })
}

/**
 * 初始化并发量仪表盘
 */
const initConcurrencyGauge = (data) => {
  const chart = echarts.init(concurrencyGaugeRef.value)
  charts.push(chart)
  chart.setOption({
    series: [{
      type: 'gauge',
      startAngle: 210, endAngle: -30,
      min: 0, max: 1000,
      progress: { show: true, width: 18 },
      axisLine: { lineStyle: { width: 18, color: [[0.3, '#4caf50'], [0.7, '#ff9800'], [1, '#f44336']] } },
      axisTick: { show: false },
      splitLine: { length: 10, lineStyle: { width: 2, color: '#999' } },
      axisLabel: { distance: 25, color: '#666', fontSize: 12 },
      pointer: { itemStyle: { color: '#00bcd4' } },
      title: { show: true, offsetCenter: [0, '70%'], fontSize: 14, color: '#666' },
      detail: {
        valueAnimation: true, fontSize: 28, fontWeight: 'bold',
        offsetCenter: [0, '45%'], color: '#0d2137',
        formatter: '{value}'
      },
      data: [{ value: data?.current || 365, name: 'TPS' }]
    }]
  })
}

/**
 * 初始化资源雷达图
 */
const initResourceRadar = (data) => {
  const chart = echarts.init(resourceRadarRef.value)
  charts.push(chart)
  chart.setOption({
    radar: {
      indicator: [
        { name: 'CPU使用率', max: 100 },
        { name: '内存使用率', max: 100 },
        { name: '磁盘IO', max: 100 },
        { name: '网络带宽', max: 100 },
        { name: '并发连接', max: 100 },
        { name: '队列深度', max: 100 }
      ],
      shape: 'polygon',
      splitNumber: 4,
      axisName: { color: '#666', fontSize: 11 }
    },
    series: [{
      type: 'radar',
      data: [{
        value: data?.resources || [72, 58, 45, 65, 80, 35],
        name: '资源使用',
        lineStyle: { color: '#00bcd4' },
        itemStyle: { color: '#00bcd4' },
        areaStyle: { color: 'rgba(0, 188, 212, 0.2)' }
      }]
    }]
  })
}

/**
 * 初始化交易成功率环形图
 */
const initTxSuccess = (data) => {
  const chart = echarts.init(txSuccessRef.value)
  charts.push(chart)
  const successRate = data?.successRate || 96.5
  chart.setOption({
    series: [{
      type: 'pie', radius: ['55%', '75%'],
      avoidLabelOverlap: false,
      label: {
        show: true, position: 'center',
        formatter: successRate + '%',
        fontSize: 28, fontWeight: 'bold', color: '#0d2137'
      },
      emphasis: {
        label: { show: true, fontSize: 30 }
      },
      data: [
        { value: successRate, name: '成功', itemStyle: { color: '#4caf50' } },
        { value: 100 - successRate, name: '失败', itemStyle: { color: '#f5f5f5' } }
      ]
    }],
    graphic: [{
      type: 'text',
      left: 'center', top: '62%',
      style: { text: '交易成功率', fontSize: 13, fill: '#999' }
    }]
  })
}

/**
 * 加载仪表盘数据
 */
const loadDashboardData = async () => {
  try {
    const res = await request.get('/dashboard/stats')
    if (res.data) {
      const d = res.data
      // 更新统计卡片
      statCards.value = [
        { label: '任务总数', value: String(d.taskTotal || 0), desc: `今日新增 ${d.taskToday || 0}`, icon: 'List', color: '#00bcd4' },
        { label: '区块链节点', value: String(d.nodeTotal || 0), desc: `在线 ${d.nodeOnline || 0}`, icon: 'Monitor', color: '#4caf50' },
        { label: '交易记录', value: String(d.txTotal || 0), desc: `待确认 ${d.txPending || 0}`, icon: 'Switch', color: '#ff9800' },
        { label: '安全告警', value: String(d.alertTotal || 0), desc: `未处理 ${d.alertPending || 0}`, icon: 'Warning', color: '#f44336' }
      ]
    }
  } catch (e) {
    console.warn('加载仪表盘数据失败，使用默认数据', e)
  }

  // 初始化所有图表（即使API失败也使用默认数据渲染）
  initTaskTrend()
  initTaskStatus()
  initNodeStatus()
  initBlockTrend()
  initConcurrencyGauge()
  initResourceRadar()
  initTxSuccess()
}

// 窗口大小变化时重绘图表
const handleResize = () => {
  charts.forEach(chart => chart?.resize())
}

onMounted(() => {
  loadDashboardData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  charts.forEach(chart => chart?.dispose())
  charts = []
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
/* ===== 仪表盘容器 ===== */
.dashboard-container {
  padding: 0;
}

/* ===== 统计卡片 ===== */
.stat-cards {
  margin-bottom: 16px;
}
.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border-top: 3px solid;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}
.stat-label {
  font-size: 13px;
  color: #8899aa;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
}
.stat-desc {
  font-size: 12px;
  color: #aaa;
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ===== 图表区域 ===== */
.chart-row {
  margin-bottom: 16px;
}
.chart-card {
  background: #fff;
  border-radius: 8px;
  padding: 16px 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}
.chart-title {
  font-size: 15px;
  font-weight: 600;
  color: #0d2137;
  margin-bottom: 12px;
  padding-left: 10px;
  border-left: 3px solid #00bcd4;
}
.chart-box {
  height: 300px;
  width: 100%;
}
</style>
