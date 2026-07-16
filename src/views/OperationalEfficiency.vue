<template>
  <div class="dashboard">
    <!-- 头部 -->
    <div class="header-row">
      <div class="header-right">
        <select class="region-filter" v-model="selectedRegion" @change="onRegionChange">
          <option value="全国">全国</option>
          <option value="华东">华东</option>
          <option value="华北">华北</option>
          <option value="华南">华南</option>
          <option value="西南">西南</option>
          <option value="西北">西北</option>
          <option value="东北">东北</option>
        </select>
        <span class="subtitle">{{ selectedRegion === '全国' ? '全国总览' : selectedRegion + '大区' }}</span>
        <button v-if="selectedRegion !== '全国'" class="back-btn" @click="resetRegion">
          ← 返回全国
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading">加载数据中...</div>

    <div v-else class="dashboard-grid">
      
      <!-- ===== 第一行：饼图/柱状图（占满整行） ===== -->
      <div class="card-item card-full-row">
        <div class="card-header">
          <h4>📈 投资效率分析</h4>
          <div class="header-right-tag">
            <span class="tag">年度客流量 / 累计投资</span>
            <span class="tag" style="color:#60a5fa;">下拉筛选切换</span>
          </div>
        </div>
        <div class="chart-wrap">
          <div ref="chartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第二行左：折线图 ===== -->
      <div class="card-item card-half-left">
        <div class="card-header">
          <h4>🚂 客货比趋势</h4>
          <span class="tag">货运量/客运量</span>
        </div>
        <div class="chart-wrap">
          <div v-if="loadingTrend" class="placeholder">加载中...</div>
          <div v-else-if="trendError" class="placeholder error">{{ trendError }}</div>
          <div v-else-if="!hasTrendData" class="placeholder empty">暂无数据</div>
          <div v-else ref="trendChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第二行右：柱状图 ===== -->
      <div class="card-item card-half-right">
        <div class="card-header">
          <h4>🏙️ 城市客流排名</h4>
          <span class="tag">日均客流量</span>
        </div>
        <div class="chart-wrap">
          <div v-if="loadingBar" class="placeholder">加载中...</div>
          <div v-else-if="barError" class="placeholder error">{{ barError }}</div>
          <div v-else-if="!hasBarData" class="placeholder empty">暂无数据</div>
          <div v-else ref="barChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第三行：3D预测柱状图（占满整行） ===== -->
      <div class="card-item card-full-row">
        <div class="card-header">
          <h4>🔮 3D预测可视化</h4>
          <div class="header-controls">
            <div class="tabs">
              <button
                v-for="tab in tabs"
                :key="tab.key"
                :class="['tab-btn', { active: predictTab === tab.key }]"
                @click="switchPredictTab(tab.key)"
              >
                {{ tab.label }}
              </button>
            </div>
            <span class="tag">{{ currentConfig.unit }}</span>
          </div>
        </div>
        <div class="predict-grid">
          <div class="predict-chart-wrap" ref="predictBarRef">
            <div v-if="predictLoading" class="placeholder">加载预测数据...</div>
            <div v-else-if="predictError" class="placeholder error">{{ predictError }}</div>
            <div v-else class="chart predict-bar"></div>
          </div>
          <div class="predict-metrics">
            <div class="metric-item">
              <span class="metric-label">本大区线路数</span>
              <span class="metric-value">{{ predictMetrics.count }}</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">预测均值</span>
              <span class="metric-value">{{ predictMetrics.avg }}</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">同比变化</span>
              <span class="metric-value" :style="{ color: predictMetrics.deltaColor }">
                {{ predictMetrics.delta }}
              </span>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, onBeforeUnmount, reactive, computed } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import axios from 'axios'
import Papa from 'papaparse'

const API_BASE = 'http://localhost:5000/api'

// ============================================================
// 状态
// ============================================================
const loading = ref(true)
const selectedRegion = ref('全国')

// ---- 图1：投资效率 ----
const chartRef = ref(null)
let chart = null
const regionData = ref([])
const detailData = ref([])
const currentRegion = ref('全国')
const selectedLines = ref({})
const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399', '#9B59B6', '#1ABC9C', '#34d399', '#f472b6', '#fbbf24', '#a78bfa', '#fb923c', '#22d3ee', '#f87171']

// ---- 图2：客货比 ----
const trendChartRef = ref(null)
const loadingTrend = ref(false)
const trendError = ref('')
const hasTrendData = ref(false)
let trendChart = null

// ---- 图3：城市柱状图 ----
const barChartRef = ref(null)
const loadingBar = ref(false)
const barError = ref('')
const hasBarData = ref(false)
let barChart = null

// ---- 图4：3D预测 ----
const predictTab = ref('1')
const predictBarRef = ref(null)
let predictBar = null
const predictData = ref([])
const predictSelectedLine = ref('')
const predictCurrentNames = ref([])
const predictLoading = ref(false)
const predictError = ref('')

const tabs = [
  { key: '1', label: '投资效率' },
  { key: '2', label: '货运客运比' },
  { key: '3', label: '客流负荷' },
]

const CONFIG = {
  1: {
    title: '投资效率',
    file: '/data/predict1_result.csv',
    histField: 'last',
    predField: 'pred',
    lastField: 'last',
    yearField: 'stat_year',
    unit: '人次/元',
    digits: 6,
  },
  2: {
    title: '货运客运比',
    file: '/data/predict2_result.csv',
    histField: 'last',
    predField: 'pred',
    lastField: 'last',
    yearField: 'stat_year',
    unit: '货运量/人次',
    digits: 4,
  },
  3: {
    title: '客流负荷',
    file: '/data/predict3_result.csv',
    histField: 'last',
    predField: 'pred',
    lastField: 'last',
    yearField: 'stat_year',
    unit: '人次/站',
    digits: 2,
  },
}

const currentConfig = computed(() => CONFIG[predictTab.value])

const predictMetrics = reactive({
  count: '-',
  avg: '-',
  delta: '-',
  deltaColor: '#94a3b8',
})

const viewControl = {
  projection: 'perspective',
  autoRotate: false,
  damping: 0.85,
  rotateSensitivity: 1.2,
  zoomSensitivity: 1,
  panSensitivity: 1,
  distance: 200,
  alpha: 28,
  beta: 35,
}

// ================================================================
// 工具函数
// ================================================================
const safeInitECharts = (element, onInit, maxRetries = 30) => {
  if (!element) return
  let retries = 0
  let isInitialized = false

  const tryInit = () => {
    if (isInitialized) return
    try {
      const rect = element.getBoundingClientRect()
      if (rect.width > 0 && rect.height > 0) {
        isInitialized = true
        onInit(element)
        return
      }
    } catch (e) {}
    retries++
    if (retries >= maxRetries) {
      console.warn('Chart init timeout')
      return
    }
    requestAnimationFrame(() => setTimeout(tryInit, 50))
  }

  if (window.ResizeObserver) {
    try {
      const observer = new ResizeObserver(() => {
        if (isInitialized) { observer.disconnect(); return }
        const rect = element.getBoundingClientRect()
        if (rect.width > 0 && rect.height > 0) {
          isInitialized = true
          observer.disconnect()
          onInit(element)
        }
      })
      observer.observe(element)
      setTimeout(() => { try { observer.disconnect() } catch (e) {} }, 5000)
    } catch (e) {}
  }
  tryInit()
}

const fmt = (v, digits) => {
  if (v == null || isNaN(v)) return '-'
  return Number(v).toLocaleString(undefined, {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  })
}

const shortName = (name) => {
  return String(name).replace(/高速铁路/g, '').replace(/铁路/g, '')
}

// ================================================================
// 解析CSV
// ================================================================
const parseCSV = async (url) => {
  try {
    const response = await fetch(url)
    const arrayBuffer = await response.arrayBuffer()
    
    let text = ''
    try {
      const decoder = new TextDecoder('gbk')
      text = decoder.decode(arrayBuffer)
      console.log('✅ 使用 GBK 解码成功')
    } catch (e) {
      try {
        const decoder = new TextDecoder('utf-8')
        text = decoder.decode(arrayBuffer)
        console.log('✅ 使用 UTF-8 解码成功')
      } catch (e2) {
        const decoder = new TextDecoder('utf-8')
        text = decoder.decode(arrayBuffer)
      }
    }
    
    console.log('解码后前100个字符:', text.substring(0, 100))
    
    const result = Papa.parse(text, {
      header: true,
      skipEmptyLines: true,
      transform: (value) => {
        const num = parseFloat(value)
        return isNaN(num) ? value : num
      }
    })
    return result.data
  } catch (error) {
    console.error('解析CSV失败:', url, error)
    throw error
  }
}

// ================================================================
// 图1：投资效率（饼图/柱状图 - 无点击下钻）
// ================================================================
const renderChart = () => {
  safeInitECharts(chartRef.value, (el) => {
    try {
      if (chart) { chart.dispose(); chart = null }
      chart = echarts.init(el)
      let option = {}

      if (currentRegion.value === '全国') {
        // 全国：显示七大区饼图
        const pieData = regionData.value.map((d, i) => ({
          name: d.region,
          value: d.avg_val,
          itemStyle: { color: colors[i % colors.length] }
        }))
        option = {
          tooltip: {
            trigger: 'item',
            backgroundColor: 'rgba(10,14,26,0.9)',
            borderColor: 'rgba(255,255,255,0.1)',
            textStyle: { color: '#fff', fontSize: 12 },
            formatter: (params) => `<strong>${params.name}</strong><br/>投资效率: ${params.value.toFixed(6)}<br/>占比: ${params.percent}%`
          },
          color: colors,
          series: [{
            type: 'pie',
            radius: ['30%', '70%'],
            center: ['50%', '55%'],
            itemStyle: { borderRadius: 6, borderColor: 'rgba(255,255,255,0.2)', borderWidth: 1 },
            label: { color: 'rgba(255,255,255,0.75)', formatter: '{b}\n{d}%', fontSize: 13 },
            labelLine: { length: 12, length2: 14, lineStyle: { color: 'rgba(255,255,255,0.3)' } },
            emphasis: { itemStyle: { shadowBlur: 20, shadowColor: 'rgba(64,158,255,0.4)' } },
            data: pieData
          }]
        }
        // ⚠️ 已删除 chart.on('click', ...) 事件
      } else {
        // 具体大区：显示各线路柱状图
        const linesMap = parseLinesData(detailData.value)
        const lineNames = Object.keys(linesMap).sort()
        const years = [...new Set(detailData.value.map(d => d.year))].sort((a, b) => a - b)
        const selected = {}
        lineNames.forEach(name => { selected[name] = false })
        selectedLines.value = selected
        const series = lineNames.map(name => ({
          name, type: 'bar',
          data: years.map(y => {
            const found = linesMap[name].find(d => d.year === y)
            return found ? found.avg_val : null
          }),
          barMaxWidth: 30
        }))
        const values = detailData.value.map(d => d.avg_val)
        const realMin = Math.min(...values)
        const realMax = Math.max(...values)
        const padding = (realMax - realMin) * 0.05 || 0.001
        option = {
          tooltip: {
            trigger: 'axis',
            backgroundColor: 'rgba(10,14,26,0.9)',
            borderColor: 'rgba(255,255,255,0.1)',
            textStyle: { color: '#fff', fontSize: 12 },
            formatter: (params) => {
              let res = `<strong>${params[0].axisValue}</strong><br/>`
              params.forEach(p => { if (p.value !== null) res += `${p.marker} ${p.seriesName}: ${p.value.toFixed(6)}<br/>` })
              return res
            }
          },
          legend: {
            type: 'scroll', top: 0, left: 'center', pageButtonPosition: 'end', height: 40,
            selected: selectedLines.value,
            textStyle: { color: 'rgba(255,255,255,0.7)', fontSize: 11 }
          },
          grid: { left: '6%', right: '6%', bottom: '15%', top: '15%', containLabel: true },
          xAxis: {
            type: 'category', data: years, name: '年份',
            nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
            axisLabel: { color: 'rgba(255,255,255,0.6)', rotate: 30 },
            axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
          },
          yAxis: {
            type: 'value', name: '平均投资效率',
            nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
            min: realMin - padding, max: realMax + padding,
            axisLabel: { color: 'rgba(255,255,255,0.6)', formatter: (v) => v.toFixed(6) },
            splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
          },
          dataZoom: [{ type: 'slider', xAxisIndex: 0, bottom: 0, height: 15, handleStyle: { color: '#409EFF' } }],
          series
        }
        chart.on('legendselectchanged', (params) => {
          selectedLines.value[params.name] = params.selected
        })
      }
      chart.setOption(option)
      chart.resize()
    } catch (e) {
      console.error('渲染图表失败:', e)
    }
  })
}

const parseLinesData = (data) => {
  const linesMap = {}
  data.forEach(item => {
    if (!linesMap[item.line_name]) {
      linesMap[item.line_name] = []
    }
    linesMap[item.line_name].push({ year: item.year, avg_val: item.avg_val })
  })
  return linesMap
}

// ================================================================
// 图2：客货比折线图
// ================================================================
const renderTrendChart = (data) => {
  safeInitECharts(trendChartRef.value, (el) => {
    try {
      if (trendChart) { trendChart.dispose(); trendChart = null }
      trendChart = echarts.init(el)
      const years = [...new Set(data.map(d => d.stat_year))].sort((a, b) => a - b)
      const displayRegions = currentRegion.value === '全国'
        ? [...new Set(data.map(d => d.macro_region))]
        : [currentRegion.value]
      const series = displayRegions.map(region => {
        const regionRows = data.filter(d => d.macro_region === region)
        return {
          name: `${region}`,
          type: 'line',
          smooth: true,
          symbol: 'circle',
          symbolSize: 6,
          lineStyle: { width: 2 },
          data: years.map(year => {
            const row = regionRows.find(d => d.stat_year === year)
            return row ? row.ratio_val : 0
          })
        }
      })
      const option = {
        tooltip: {
          trigger: 'axis',
          backgroundColor: 'rgba(10,14,26,0.9)',
          borderColor: 'rgba(255,255,255,0.1)',
          textStyle: { color: '#fff', fontSize: 12 },
          formatter: (params) => {
            let res = `<strong>${params[0].axisValue}年</strong><br/>`
            params.forEach(p => {
              if (p.value !== null) res += `${p.marker} ${p.seriesName}: ${p.value.toFixed(4)}<br/>`
            })
            return res
          }
        },
        legend: {
          type: 'scroll', top: 0, left: 'center', pageButtonPosition: 'end', height: 40,
          textStyle: { color: 'rgba(255,255,255,0.7)', fontSize: 11 }
        },
        grid: { left: '10%', right: '6%', bottom: '15%', top: '20%', containLabel: true },
        xAxis: {
          type: 'category', data: years, name: '年份',
          nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
          axisLabel: { color: 'rgba(255,255,255,0.6)', fontSize: 12 },
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
        },
        yAxis: {
          type: 'value', name: '客货比',
          nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
          axisLabel: { color: 'rgba(255,255,255,0.6)', fontSize: 12, formatter: (v) => v.toFixed(2) },
          splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
        },
        series
      }
      trendChart.setOption(option)
      trendChart.resize()
    } catch (e) {
      console.error('渲染客货比趋势图失败:', e)
    }
  })
}

// ================================================================
// 图3：城市柱状图
// ================================================================
const renderBarChart = (data) => {
  safeInitECharts(barChartRef.value, (el) => {
    try {
      if (barChart) { barChart.dispose(); barChart = null }
      barChart = echarts.init(el)
      const cityMap = {}
      data.forEach(item => {
        if (!cityMap[item.city]) { cityMap[item.city] = [] }
        cityMap[item.city].push(item.load_val)
      })
      const cityData = Object.keys(cityMap).map(city => ({
        city: city,
        avg_load: cityMap[city].reduce((a, b) => a + b, 0) / cityMap[city].length
      }))
      const sortedData = cityData.sort((a, b) => b.avg_load - a.avg_load)
      const topCities = sortedData.slice(0, 12)
      const cities = topCities.map(d => d.city)
      const values = topCities.map(d => d.avg_load)
      const option = {
        tooltip: {
          trigger: 'axis',
          backgroundColor: 'rgba(10,14,26,0.9)',
          borderColor: 'rgba(255,255,255,0.1)',
          textStyle: { color: '#fff', fontSize: 12 },
          formatter: (params) => {
            const p = params[0]
            return `<strong>${p.name}</strong><br/>日均客流量: ${p.value.toFixed(0)} 万人次`
          }
        },
        grid: { left: '12%', right: '8%', top: '10%', bottom: '20%', containLabel: true },
        xAxis: {
          type: 'category',
          data: cities,
          axisLabel: { color: 'rgba(255,255,255,0.6)', fontSize: 10, rotate: 30, interval: 0 },
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
        },
        yAxis: {
          type: 'value',
          name: '日均客流量（万人次）',
          nameTextStyle: { color: 'rgba(255,255,255,0.5)', fontSize: 11 },
          axisLabel: { color: 'rgba(255,255,255,0.6)', fontSize: 11 },
          splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)', type: 'dashed' } }
        },
        series: [{
          type: 'bar',
          data: values.map((val) => ({
            value: val,
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: '#409EFF' },
                { offset: 1, color: 'rgba(64,158,255,0.3)' }
              ]),
              borderRadius: [4, 4, 0, 0]
            }
          })),
          barWidth: '55%',
          label: {
            show: true,
            position: 'top',
            formatter: (params) => params.value.toFixed(0),
            fontSize: 10,
            color: 'rgba(255,255,255,0.7)'
          }
        }]
      }
      barChart.setOption(option)
      barChart.resize()
    } catch (e) {
      console.error('渲染城市柱状图失败:', e)
    }
  })
}

// ================================================================
// 图4：3D预测柱状图
// ================================================================
const renderPredictBar = () => {
  console.log('===== renderPredictBar 被调用了 =====')
  console.log('predictBarRef.value:', predictBarRef.value)
  
  const container = predictBarRef.value
  if (!container) {
    console.log('容器不存在，延迟重试')
    setTimeout(() => renderPredictBar(), 100)
    return
  }
  
  const el = container.querySelector('.chart')
  if (!el) {
    console.log('图表元素不存在，延迟重试')
    setTimeout(() => renderPredictBar(), 100)
    return
  }
  
  console.log('找到图表元素，开始初始化')
  
  safeInitECharts(el, (chartEl) => {
    console.log('===== safeInitECharts 回调执行了 =====')
    try {
      if (predictBar) { predictBar.dispose(); predictBar = null }
      predictBar = echarts.init(chartEl)
      console.log('echarts初始化成功')

      const cfg = currentConfig.value
      
      let data = predictData.value
      console.log('总数据长度:', data.length)
      
      if (data.length > 0) {
        console.log('原始数据第一条:', data[0])
        console.log('所有字段名:', Object.keys(data[0]))
        console.log('直接取pred:', data[0]['pred'])
        console.log('直接取last:', data[0]['last'])
        console.log('cfg.predField:', cfg.predField)
        console.log('cfg.lastField:', cfg.lastField)
      }
      
      if (selectedRegion.value !== '全国') {
        data = data.filter(d => d.macro_region === selectedRegion.value)
      }
      console.log('筛选后数据长度:', data.length)

      if (!data.length) {
        console.log('❌ 没有数据')
        predictBar.clear()
        predictMetrics.count = '-'
        predictMetrics.avg = '-'
        predictMetrics.delta = '-'
        return
      }

      const sorted = data.sort((a, b) => (b['pred'] || 0) - (a['pred'] || 0))
      
      const topData = sorted.slice(0, 30)
      console.log('topData长度:', topData.length)
      console.log('topData第一条:', topData[0])

      const names = topData.map(d => d.line_name)
      const lastVals = topData.map(d => parseFloat(d['last']) || 0)
      const predVals = topData.map(d => parseFloat(d['pred']) || 0)
      
      console.log('lastVals前5个:', lastVals.slice(0, 5))
      console.log('predVals前5个:', predVals.slice(0, 5))

      const predAvg = predVals.reduce((s, v) => s + v, 0) / predVals.length
      const lastAvg = lastVals.reduce((s, v) => s + v, 0) / lastVals.length
      const deltaPct = lastAvg > 0 ? ((predAvg - lastAvg) / lastAvg) * 100 : 0

      predictMetrics.count = topData.length
      predictMetrics.avg = fmt(predAvg, cfg.digits) + ' ' + cfg.unit
      predictMetrics.delta = (deltaPct >= 0 ? '+' : '') + deltaPct.toFixed(2) + '%'
      predictMetrics.deltaColor = deltaPct >= 0 ? '#34d399' : '#fb7185'

      predictCurrentNames.value = names
      const shortNames = names.map(shortName)

      const allVals = [...lastVals, ...predVals].filter(v => v != null && !isNaN(v))
      const dataMin = Math.min(...allVals)
      const dataMax = Math.max(...allVals)
      const span = Math.max(dataMax - dataMin, Math.abs(dataMax) * 0.02, 0.001)
      const zMin = dataMin - span * 0.35
      const zMax = dataMax + span * 0.25

      const barData = []
      names.forEach((_, i) => {
        barData.push({
          value: [i, 0, lastVals[i]],
          itemStyle: { color: '#34d399' },
          lineName: names[i],
          kind: '2023实际'
        })
        barData.push({
          value: [i, 1, predVals[i]],
          itemStyle: { color: '#fbbf24' },
          lineName: names[i],
          kind: '2024预测'
        })
      })
      console.log('barData前3个:', barData.slice(0, 3))

      predictBar.setOption({
        backgroundColor: 'transparent',
        title: {
          text: `${selectedRegion.value}｜各线路 2023实际 vs 2024预测（3D）`,
          subtext: `单位：${cfg.unit} · 点击柱体查看详情`,
          left: 12,
          top: 8,
          textStyle: { color: '#e2e8f0', fontSize: 14 },
          subtextStyle: { color: '#94a3b8', fontSize: 12 }
        },
        tooltip: {
          formatter: (p) => {
            const v = p.value?.[2]
            return `${p.data.lineName}<br/>${p.data.kind}：${fmt(v, cfg.digits)} ${cfg.unit}`
          }
        },
        xAxis3D: {
          type: 'category',
          data: shortNames,
          name: '线路',
          axisLabel: { color: '#94a3b8', fontSize: 10, interval: 35 }
        },
        yAxis3D: {
          type: 'category',
          data: ['2023实际', '2024预测'],
          axisLabel: { color: '#94a3b8', fontSize: 12 }
        },
        zAxis3D: {
          type: 'value',
          min: zMin,
          max: zMax,
          name: cfg.unit,
          nameTextStyle: { color: '#94a3b8' },
          axisLabel: { color: '#94a3b8' }
        },
        grid3D: {
          boxWidth: 220,
          boxDepth: 70,
          boxHeight: 90,
          top: 20,
          light: {
            main: { intensity: 1.25, shadow: true },
            ambient: { intensity: 0.45 }
          },
          viewControl: {
            ...viewControl,
            distance: Math.max(180, 90 + names.length * 4),
            beta: 40
          },
          environment: 'none'
        },
        series: [{
          type: 'bar3D',
          data: barData,
          shading: 'lambert',
          bevelSize: 0.2,
          minHeight: 5,
          barSize: 20,
          emphasis: {
            itemStyle: { color: '#38bdf8' }
          }
        }]
      }, true)

      predictBar.resize()
      console.log('✅ 3D图表渲染完成')
    } catch (e) {
      console.error('渲染3D预测图失败:', e)
      predictError.value = '渲染失败: ' + e.message
    }
  })
}

// ================================================================
// 加载3D预测数据
// ================================================================
const loadPredictData = async () => {
  console.log('===== loadPredictData 开始 =====')
  predictLoading.value = true
  predictError.value = ''
  predictSelectedLine.value = ''
  try {
    const cfg = currentConfig.value
    console.log('加载CSV:', cfg.file)
    const data = await parseCSV(cfg.file)
    console.log('CSV解析完成，数据行数:', data.length)
    console.log('前3条数据:', data.slice(0, 3))
    predictData.value = data
    predictLoading.value = false
    console.log('predictData已赋值，长度:', predictData.value.length)
    await nextTick()
    await nextTick()
    await nextTick()
    console.log('nextTick完成，predictBarRef.value:', predictBarRef.value)
    setTimeout(() => {
      console.log('开始执行renderPredictBar')
      renderPredictBar()
    }, 500)
  } catch (error) {
    console.error('加载预测数据失败:', error)
    predictError.value = '加载数据失败: ' + error.message
    predictLoading.value = false
  }
}

const switchPredictTab = (key) => {
  predictTab.value = key
  loadPredictData()
}

// ================================================================
// API 数据请求
// ================================================================
const fetchRegions = async () => {
  try {
    const res = await axios.get(`${API_BASE}/investment/efficiency`)
    regionData.value = res.data
  } catch (error) {
    console.error('获取大区数据失败:', error)
  }
}

const fetchDetail = async (region) => {
  try {
    const res = await axios.get(`${API_BASE}/investment/detail`, { params: { region } })
    detailData.value = res.data
    await nextTick()
    setTimeout(() => renderChart(), 150)
  } catch (error) {
    console.error('获取线路详情失败:', error)
  }
}

const fetchTrendData = async () => {
  loadingTrend.value = true
  trendError.value = ''
  try {
    const res = await axios.get(`${API_BASE}/investment/ratio_heatmap`)
    if (res.data && Array.isArray(res.data) && res.data.length > 0) {
      hasTrendData.value = true
      loadingTrend.value = false
      await nextTick()
      setTimeout(() => renderTrendChart(res.data), 150)
    } else {
      trendError.value = '数据为空'
      loadingTrend.value = false
    }
  } catch (error) {
    console.error('获取客货比数据失败:', error)
    trendError.value = '请求失败'
    loadingTrend.value = false
  }
}

const fetchBarData = async () => {
  loadingBar.value = true
  barError.value = ''
  hasBarData.value = false
  try {
    const regionParam = selectedRegion.value === '全国' ? undefined : selectedRegion.value
    const res = await axios.get(`${API_BASE}/investment/city_load`, {
      params: { region: regionParam }
    })
    if (res.data && res.data.length > 0) {
      hasBarData.value = true
      loadingBar.value = false
      await nextTick()
      setTimeout(() => renderBarChart(res.data), 150)
    } else {
      barError.value = '暂无数据'
      loadingBar.value = false
    }
  } catch (error) {
    console.error('获取城市数据失败:', error)
    barError.value = '请求失败'
    loadingBar.value = false
  }
}

// ================================================================
// 交互 - 筛选器控制（点击饼图无反应）
// ================================================================
const onRegionChange = async () => {
  // 更新 currentRegion（控制饼图/柱状图显示）
  currentRegion.value = selectedRegion.value
  
  if (selectedRegion.value !== '全国') {
    // 加载该大区的线路数据，渲染柱状图
    await fetchDetail(selectedRegion.value)
  } else {
    // 回到全国，清空线路数据，渲染饼图
    detailData.value = []
    await nextTick()
    setTimeout(() => renderChart(), 150)
  }
  
  // 刷新其他图表
  fetchTrendData()
  fetchBarData()
  predictSelectedLine.value = ''
  setTimeout(() => renderPredictBar(), 200)
}

const resetRegion = () => {
  selectedRegion.value = '全国'
  onRegionChange()
}

// ================================================================
// 窗口自适应
// ================================================================
const handleResize = () => {
  try {
    if (chart) chart.resize()
    if (trendChart) trendChart.resize()
    if (barChart) barChart.resize()
    if (predictBar) predictBar.resize()
  } catch (e) {}
}

// ================================================================
// 初始化
// ================================================================
const init = async () => {
  loading.value = true
  try {
    await fetchRegions()
    await Promise.all([
      fetchTrendData(),
      fetchBarData(),
      loadPredictData()
    ])
  } catch (e) {
    console.error('初始化数据失败:', e)
  } finally {
    loading.value = false
    await nextTick()
    setTimeout(() => renderChart(), 200)
  }
}

// ================================================================
// 生命周期
// ================================================================
onMounted(() => {
  init()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  if (chart) { chart.dispose(); chart = null }
  if (trendChart) { trendChart.dispose(); trendChart = null }
  if (barChart) { barChart.dispose(); barChart = null }
  if (predictBar) { predictBar.dispose(); predictBar = null }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard {
  background: #0a0e1a;
  padding: 12px 16px;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: visible;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  grid-template-rows: 1.8fr 1.8fr 1.8fr;
  gap: 10px;
  flex: 1;
  min-height: 1600px;
}

.header-row {
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.header-row h2 { margin: 0; color: #fff; font-size: 18px; }
.header-right { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }

.region-filter {
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.15);
  color: #fff;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 13px;
  height: 30px;
  outline: none;
  cursor: pointer;
}
.region-filter:hover { background: rgba(255,255,255,0.12); }
.region-filter option { background: #1e2433; color: #fff; }

.subtitle { font-size: 13px; color: #409EFF; font-weight: 600; }

.back-btn {
  padding: 4px 14px;
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.7);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 20px;
  cursor: pointer;
  font-size: 12px;
  height: 30px;
  transition: all 0.2s;
}
.back-btn:hover { background: rgba(64,158,255,0.2); color: #409EFF; }

.loading { text-align: center; padding: 60px; color: rgba(255,255,255,0.4); font-size: 16px; }

.card-item {
  background: rgba(255,255,255,0.04);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.06);
  box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  padding: 12px 14px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.card-full-row {
  grid-column: 1 / 4;
  min-height: 0;
}

.card-half-left {
  grid-column: 1 / 3;
  min-height: 0;
}

.card-half-right {
  grid-column: 3 / 4;
  min-height: 0;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
  flex-shrink: 0;
}
.card-header h4 { margin: 0; color: #fff; font-size: 14px; }
.header-right-tag { display: flex; gap: 6px; align-items: center; }

.tag {
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 10px;
  color: rgba(255,255,255,0.4);
  border: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
  white-space: nowrap;
}

.header-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tabs {
  display: flex;
  gap: 3px;
  background: rgba(255,255,255,0.05);
  border-radius: 6px;
  padding: 2px;
}

.tab-btn {
  padding: 2px 10px;
  border: none;
  border-radius: 4px;
  font-size: 11px;
  color: rgba(255,255,255,0.4);
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
}
.tab-btn:hover { color: #fff; }
.tab-btn.active {
  background: rgba(64,158,255,0.2);
  color: #409EFF;
}

.chart-wrap {
  flex: 1;
  min-height: 0;
  position: relative;
}

.chart {
  width: 100%;
  height: 100%;
  min-height: 200px;
}

.predict-grid {
  display: grid;
  grid-template-columns: 4fr 1fr;
  gap: 12px;
  flex: 1;
  min-height: 0;
}

.predict-chart-wrap {
  flex: 1;
  min-height: 0;
  position: relative;
}

.predict-bar {
  width: 100%;
  height: 100%;
  min-height: 220px;
}

.predict-metrics {
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
}

.metric-item {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px;
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.metric-label {
  font-size: 11px;
  color: rgba(255,255,255,0.35);
}
.metric-value {
  font-size: 16px;
  font-weight: 600;
  color: #e2e8f0;
}

.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 60px;
  color: rgba(255,255,255,0.3);
  font-size: 13px;
}
.placeholder.error { color: #F56C6C; }
.placeholder.empty { color: #E6A23C; }

@media (max-width: 1024px) {
  .dashboard-grid {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto auto auto;
  }
  .card-full-row { grid-column: 1 / 3; }
  .card-half-left { grid-column: 1 / 2; }
  .card-half-right { grid-column: 2 / 3; }
  .predict-grid { grid-template-columns: 2fr 1fr; }
}

@media (max-width: 768px) {
  .dashboard { padding: 8px; height: auto; overflow: auto; }
  .header-row { flex-direction: column; align-items: flex-start; gap: 8px; }
  .dashboard-grid { grid-template-columns: 1fr; grid-template-rows: auto; }
  .card-full-row { grid-column: 1 / 2; min-height: 260px; }
  .card-half-left { grid-column: 1 / 2; min-height: 260px; }
  .card-half-right { grid-column: 1 / 2; min-height: 260px; }
  .predict-grid { grid-template-columns: 1fr; }
  .predict-metrics { flex-direction: row; flex-wrap: wrap; }
  .metric-item { flex: 1; min-width: 60px; }
}
</style>