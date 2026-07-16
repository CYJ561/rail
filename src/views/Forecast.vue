<template>
  <div class="dashboard">
    <div class="container">
      <div class="charts-grid">
        <!-- ===== 1. 各区域综合指标对比 ===== -->
        <div class="chart-card full">
          <div class="card-header">
            <h3>📊 各区域综合指标对比</h3>
            <span class="tag">区域维度</span>
          </div>
          <div ref="regionChartRef" class="chart-container"></div>
        </div>

        <!-- ===== 2. 站点等级分析 ===== -->
        <div class="chart-card half">
          <div class="card-header">
            <h3>🎯 站点等级分析</h3>
            <span class="tag">等级分布</span>
          </div>
          <div ref="rankChartRef" class="chart-container"></div>
        </div>

        <!-- ===== 3. 枢纽vs普通站点 ===== -->
        <div class="chart-card half">
          <div class="card-header">
            <h3>🔄 枢纽vs普通站点</h3>
            <span class="tag">对比分析</span>
          </div>
          <div ref="hubChartRef" class="chart-container"></div>
        </div>

        <!-- ===== 4. 站台资源占有率TOP20 ===== -->
        <div class="chart-card half">
          <div class="card-header">
            <h3>🏢 站台资源占有率TOP20</h3>
            <span class="tag">资源效率</span>
          </div>
          <div ref="platformChartRef" class="chart-container small"></div>
        </div>

        <!-- ===== 5. 换乘配套充裕度 ===== -->
        <div class="chart-card half">
          <div class="card-header">
            <h3>🌐 换乘配套充裕度</h3>
            <span class="tag">换乘效率</span>
          </div>
          <div ref="transferChartRef" class="chart-container small"></div>
        </div>

        <!-- ===== 6. 核心指标对比分析 ===== -->
        <div class="chart-card full">
          <div class="card-header">
            <h3>🏛️ 核心指标对比分析</h3>
            <span class="tag">多维度对比</span>
          </div>
          <div ref="metricComparisonChartRef" class="chart-container large"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

// ===== 图表引用 =====
const regionChartRef = ref(null)
const rankChartRef = ref(null)
const hubChartRef = ref(null)
const platformChartRef = ref(null)
const transferChartRef = ref(null)
const metricComparisonChartRef = ref(null)

// ===== 图表实例 =====
let regionChart = null
let rankChart = null
let hubChart = null
let platformChart = null
let transferChart = null
let metricComparisonChart = null

// ===== 数据状态 =====
let allData = null

// ============================================================
// 颜色方案
// ============================================================
const COLORS = {
  primary: '#4fc3f7',
  primaryDark: '#0288d1',
  success: '#66bb6a',
  warning: '#ffa726',
  danger: '#ef5350',
  purple: '#a78bfa',
  pink: '#f472b6',
  gradient: ['#4fc3f7', '#0288d1'],
  gradientGreen: ['#66bb6a', '#2e7d32'],
  gradientOrange: ['#ffa726', '#f57c00'],
}

// ============================================================
// 工具函数
// ============================================================
const safeInitChart = (element, option) => {
  if (!element) return null
  try {
    const chart = echarts.init(element, 'dark')
    chart.setOption(option)
    return chart
  } catch (e) {
    console.error('Chart init error:', e)
    return null
  }
}

// ============================================================
// 加载数据
// ============================================================
const loadData = async () => {
  try {
    const response = await axios.get('/api/stations/analysis', {
      params: { year: 2023, region: '全国' }
    })
    const result = response.data
    if (result.code === 200) {
      allData = result.data
      return true
    }
    return false
  } catch (error) {
    console.error('加载数据失败:', error)
    return false
  }
}

// ============================================================
// 渲染所有图表
// ============================================================
const renderAll = () => {
  if (!allData) return

  const d = allData.overview

  renderRegionChart()
  renderRankChart()
  renderHubChart()
  renderPlatformChart()
  renderTransferChart()
  renderMetricComparisonChart()
}

// ============================================================
// 各图表渲染函数
// ============================================================
const renderRegionChart = () => {
  const data = allData.region_stats
  if (!data || data.length === 0) return
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' }
    },
    legend: {
      data: ['站点数', '线路数', '客运量(万)'],
      bottom: 0,
      textStyle: { color: '#94a3b8', fontSize: 12 },
      icon: 'roundRect',
      itemWidth: 16,
      itemHeight: 6
    },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(d => d.macro_region),
      axisLabel: { color: '#94a3b8', fontSize: 12 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } }
    },
    yAxis: [
      {
        type: 'value',
        name: '数量',
        axisLabel: { color: '#94a3b8' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
      },
      {
        type: 'value',
        name: '客运量',
        axisLabel: { color: '#94a3b8' },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
      }
    ],
    series: [
      {
        name: '站点数',
        type: 'bar',
        data: data.map(d => d.station_count),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#4fc3f7' },
            { offset: 1, color: 'rgba(79,195,247,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '线路数',
        type: 'bar',
        data: data.map(d => d.line_count),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#66bb6a' },
            { offset: 1, color: 'rgba(102,187,106,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '客运量(万)',
        type: 'line',
        yAxisIndex: 1,
        data: data.map(d => Math.round(d.total_passenger / 10000)),
        smooth: true,
        lineStyle: { color: '#ffa726', width: 3 },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: { color: '#ffa726', borderColor: '#fff', borderWidth: 2 }
      }
    ]
  }
  regionChart = safeInitChart(regionChartRef.value, option)
}

const renderRankChart = () => {
  const data = allData.rank_stats
  if (!data || data.length === 0) return
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' }
    },
    legend: {
      data: ['站台资源占有率', '换乘配套充裕度', '空间人均占比'],
      bottom: 0,
      textStyle: { color: '#94a3b8', fontSize: 11 },
      icon: 'roundRect',
      itemWidth: 14,
      itemHeight: 5
    },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(d => d.station_rank),
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
    },
    series: [
      {
        name: '站台资源占有率',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_platform_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#4fc3f7' },
            { offset: 1, color: 'rgba(79,195,247,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '换乘配套充裕度',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_transfer_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#66bb6a' },
            { offset: 1, color: 'rgba(102,187,106,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '空间人均占比',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_space_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#ffa726' },
            { offset: 1, color: 'rgba(255,167,38,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  }
  rankChart = safeInitChart(rankChartRef.value, option)
}

const renderHubChart = () => {
  const data = allData.hub_comparison
  if (!data || data.length === 0) return
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' }
    },
    legend: {
      data: ['站台资源占有率', '换乘配套充裕度', '空间人均占比'],
      bottom: 0,
      textStyle: { color: '#94a3b8', fontSize: 11 },
      icon: 'roundRect',
      itemWidth: 14,
      itemHeight: 5
    },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(d => d.is_transport_hub === '是' ? '🚉 交通枢纽' : '📍 普通站点'),
      axisLabel: { color: '#94a3b8', fontSize: 12 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
    },
    series: [
      {
        name: '站台资源占有率',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_platform_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#4fc3f7' },
            { offset: 1, color: 'rgba(79,195,247,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '换乘配套充裕度',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_transfer_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#66bb6a' },
            { offset: 1, color: 'rgba(102,187,106,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '空间人均占比',
        type: 'bar',
        data: data.map(d => parseFloat(d.avg_space_ratio).toFixed(4)),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#ffa726' },
            { offset: 1, color: 'rgba(255,167,38,0.3)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  }
  hubChart = safeInitChart(hubChartRef.value, option)
}

const renderPlatformChart = () => {
  const data = allData.top_stations
  if (!data || data.length === 0) return
  const topData = data.slice(0, 10)
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' },
      formatter: (params) => {
        const p = params[0]
        return `<strong>${p.name}</strong><br/>站台资源占有率: ${p.value}`
      }
    },
    grid: { left: '15%', right: '6%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      name: '站台/万人次',
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
    },
    yAxis: {
      type: 'category',
      data: topData.map(d => d.station_name.length > 6 ? d.station_name.slice(0, 6) + '..' : d.station_name),
      inverse: true,
      axisLabel: { color: '#94a3b8', fontSize: 11 }
    },
    series: [{
      type: 'bar',
      data: topData.map(d => parseFloat(d.platform_resource_ratio).toFixed(4)),
      barWidth: '50%',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#4fc3f7' },
          { offset: 1, color: 'rgba(79,195,247,0.3)' }
        ]),
        borderRadius: [0, 4, 4, 0]
      },
      label: {
        show: true,
        position: 'right',
        formatter: (params) => params.value,
        fontSize: 10,
        color: '#94a3b8'
      }
    }]
  }
  platformChart = safeInitChart(platformChartRef.value, option)
}

const renderTransferChart = () => {
  const data = allData.top_stations
  if (!data || data.length === 0) return
  const topData = data.slice(0, 10)
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' },
      formatter: (params) => {
        const p = params[0]
        return `<strong>${p.name}</strong><br/>换乘配套充裕度: ${p.value}`
      }
    },
    grid: { left: '15%', right: '6%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      name: '条/座站台',
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
    },
    yAxis: {
      type: 'category',
      data: topData.map(d => d.station_name.length > 6 ? d.station_name.slice(0, 6) + '..' : d.station_name),
      inverse: true,
      axisLabel: { color: '#94a3b8', fontSize: 11 }
    },
    series: [{
      type: 'bar',
      data: topData.map(d => parseFloat(d.transfer_matching_ratio).toFixed(4)),
      barWidth: '50%',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#66bb6a' },
          { offset: 1, color: 'rgba(102,187,106,0.3)' }
        ]),
        borderRadius: [0, 4, 4, 0]
      },
      label: {
        show: true,
        position: 'right',
        formatter: (params) => params.value,
        fontSize: 10,
        color: '#94a3b8'
      }
    }]
  }
  transferChart = safeInitChart(transferChartRef.value, option)
}

const renderMetricComparisonChart = () => {
  const data = allData.city_stats
  if (!data || data.length === 0) return
  const topData = data.slice(0, 15)
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(79,195,247,0.3)',
      textStyle: { color: '#e2e8f0' }
    },
    legend: {
      data: ['站台资源占有率', '换乘配套充裕度', '空间人均占比'],
      bottom: 0,
      textStyle: { color: '#94a3b8', fontSize: 11 },
      icon: 'roundRect',
      itemWidth: 14,
      itemHeight: 5
    },
    grid: { left: '3%', right: '4%', bottom: '18%', containLabel: true },
    xAxis: {
      type: 'category',
      data: topData.map(d => d.city),
      axisLabel: { color: '#94a3b8', fontSize: 10, rotate: 45 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#94a3b8', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
    },
    series: [
      {
        name: '站台资源占有率',
        type: 'line',
        data: topData.map(d => parseFloat(d.avg_platform_ratio).toFixed(4)),
        smooth: true,
        lineStyle: { color: '#4fc3f7', width: 3 },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: { color: '#4fc3f7', borderColor: '#fff', borderWidth: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(79,195,247,0.3)' },
            { offset: 1, color: 'rgba(79,195,247,0)' }
          ])
        }
      },
      {
        name: '换乘配套充裕度',
        type: 'line',
        data: topData.map(d => parseFloat(d.avg_transfer_ratio).toFixed(4)),
        smooth: true,
        lineStyle: { color: '#66bb6a', width: 3 },
        symbol: 'diamond',
        symbolSize: 9,
        itemStyle: { color: '#66bb6a', borderColor: '#fff', borderWidth: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(102,187,106,0.3)' },
            { offset: 1, color: 'rgba(102,187,106,0)' }
          ])
        }
      },
      {
        name: '空间人均占比',
        type: 'line',
        data: topData.map(d => parseFloat(d.avg_space_ratio).toFixed(4)),
        smooth: true,
        lineStyle: { color: '#ffa726', width: 3 },
        symbol: 'triangle',
        symbolSize: 9,
        itemStyle: { color: '#ffa726', borderColor: '#fff', borderWidth: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(255,167,38,0.3)' },
            { offset: 1, color: 'rgba(255,167,38,0)' }
          ])
        }
      }
    ]
  }
  metricComparisonChart = safeInitChart(metricComparisonChartRef.value, option)
}

// ============================================================
// 窗口自适应
// ============================================================
const handleResize = () => {
  const charts = [regionChart, rankChart, hubChart, platformChart, transferChart, metricComparisonChart]
  charts.forEach(chart => { 
    if (chart) {
      setTimeout(() => {
        chart.resize()
      }, 100)
    }
  })
}
// ============================================================
// 初始化
// ============================================================
const init = async () => {
  console.log('🚀 加载数据...')
  const success = await loadData()
  if (success) {
    await nextTick()
    renderAll()
    console.log('✅ 渲染完成')
  } else {
    console.error('❌ 数据加载失败')
  }
}

// ============================================================
// 生命周期
// ============================================================
onMounted(() => {
  init()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  const charts = [regionChart, rankChart, hubChart, platformChart, transferChart, metricComparisonChart]
  charts.forEach(chart => {
    if (chart) { chart.dispose(); chart = null }
  })
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.dashboard {
  font-family: 'Microsoft YaHei', 'PingFang SC', Arial, sans-serif;
  background: #0a0e1a;
  color: #fff;
  min-height: 100vh;
  overflow-x: hidden;
  background-image:
    radial-gradient(ellipse at 20% 50%, rgba(79, 195, 247, 0.05) 0%, transparent 60%),
    radial-gradient(ellipse at 80% 20%, rgba(167, 139, 250, 0.04) 0%, transparent 50%);
}

/* ===== 头部 ===== */
.header {
  background: linear-gradient(135deg, rgba(13, 27, 42, 0.95) 0%, rgba(27, 38, 59, 0.9) 100%);
  backdrop-filter: blur(20px);
  padding: 18px 32px;
  border-bottom: 1px solid rgba(79, 195, 247, 0.15);
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo-icon {
  font-size: 32px;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(79, 195, 247, 0.1);
  border-radius: 12px;
  border: 1px solid rgba(79, 195, 247, 0.15);
}

.title {
  font-size: 24px;
  font-weight: 700;
  background: linear-gradient(135deg, #4fc3f7 0%, #81d4fa 50%, #a78bfa 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 13px;
  color: #64748b;
  margin-top: 2px;
  letter-spacing: 0.5px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(255, 255, 255, 0.04);
  padding: 6px 16px 6px 12px;
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #34d399;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%,
  100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.5;
    transform: scale(1.3);
  }
}

.status-text {
  font-size: 12px;
  color: #94a3b8;
}

/* ===== 容器 ===== */
.container {
  padding: 20px 28px;
  max-width: 1500px;
  margin: 0;
  width: 100%;
}

/* ===== 图表网格 ===== */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

/* ===== 卡片 ===== */
.chart-card {
  background: linear-gradient(145deg, rgba(26, 35, 50, 0.85), rgba(22, 33, 62, 0.85));
  backdrop-filter: blur(20px);
  border-radius: 14px;
  padding: 20px 22px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
}

.chart-card:hover {
  border-color: rgba(79, 195, 247, 0.15);
  box-shadow: 0 8px 40px rgba(79, 195, 247, 0.05);
}

.chart-card.full {
  grid-column: span 2;
}

.chart-card.half {
  grid-column: span 1;
}

/* ===== 卡片头 ===== */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.card-header h3 {
  font-size: 15px;
  font-weight: 600;
  color: #e2e8f0;
  letter-spacing: 0.3px;
}

.tag {
  font-size: 11px;
  color: #94a3b8;
  background: rgba(255, 255, 255, 0.05);
  padding: 3px 12px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  flex-shrink: 0;
}

/* ===== 图表容器 ===== */
.chart-container {
  height: 320px;
  width: 100%;
}

.chart-container.large {
  height: 380px;
}

.chart-container.small {
  height: 260px;
}


/* ===== 响应式 ===== */
@media (max-width: 1200px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
  .chart-card.full {
    grid-column: span 1;
  }
  .chart-card.half {
    grid-column: span 1;
  }
  .metric-info {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    padding: 14px 18px;
  }
  .header-left {
    flex-wrap: wrap;
  }
  .title {
    font-size: 18px;
  }
  .container {
    padding: 12px 14px;
  }
  .chart-card {
    padding: 14px 16px;
  }
  .chart-container {
    height: 250px;
  }
  .chart-container.large {
    height: 280px;
  }
  .chart-container.small {
    height: 200px;
  }
  .metric-info {
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .metric-value {
    font-size: 16px;
  }
  .header-right {
    display: none;
  }
}
</style>