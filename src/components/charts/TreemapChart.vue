<template>
  <div class="treemap-wrapper">
    <!-- 树图控制栏 -->
    <div class="controls">
      <button v-if="drillLine || drillYear" class="back-btn tiny-btn" @click="goBack">
        ← 返回{{ drillYear ? '逐年对比' : '线路总览' }}
      </button>
      <select v-model="loadRegion" class="tiny-select" @change="handleRegionChange">
        <option value="华东">华东</option>
        <option value="华北">华北</option>
        <option value="华南">华南</option>
        <option value="西南">西南</option>
        <option value="西北">西北</option>
        <option value="东北">东北</option>
      </select>
    </div>

    <!-- 图表容器 -->
    <div class="chart-container-box">
      <div v-if="loading" class="loading-text">加载树图数据...</div>
      <div v-else-if="errorMsg" class="loading-text error">{{ errorMsg }}</div>
      <div v-else-if="!hasData" class="loading-text empty">📭 暂无树图数据</div>
      <div v-else ref="chartRef" class="chart-box"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const props = defineProps({
  year: { type: Number, default: 2023 },
  apiBase: { type: String, default: 'http://localhost:5000/api' }
})

const API_BASE = props.apiBase

// ===== 状态管理 =====
const chartRef = ref(null)
const loading = ref(false)
const errorMsg = ref('')
const hasData = ref(false)
const loadRegion = ref('华东')
const drillLine = ref(null)
const drillYear = ref(null)
let chart = null

// ===== 调色板 =====
const TILE_PALETTE = [
  ['#a7f3d0', '#2dd4bf'],
  ['#bae6fd', '#38bdf8'],
  ['#bfdbfe', '#60a5fa'],
  ['#c7d2fe', '#818cf8'],
  ['#ddd6fe', '#a78bfa'],
  ['#fbcfe8', '#f472b6'],
  ['#fecdd3', '#fb7185'],
  ['#fed7aa', '#fb923c'],
  ['#fef08a', '#facc15'],
  ['#bbf7d0', '#4ade80'],
]

// ===== 辅助函数：立体玻璃光效 =====
const glazeOverlay = (base) => {
  return new echarts.graphic.RadialGradient(0.22, 0.18, 0.85, [
    { offset: 0, color: 'rgba(255,255,255,0.72)' },
    { offset: 0.32, color: 'rgba(255,255,255,0.22)' },
    { offset: 1, color: base },
  ])
}

// ===== 渲染树图 =====
const renderTreemap = (data) => {
  if (!chartRef.value) return
  if (chart) { chart.dispose(); chart = null }
  chart = echarts.init(chartRef.value, 'dark')

  const regionData = data.filter(d => d.macro_region === loadRegion.value)
  if (regionData.length === 0) return

  const lineNames = [...new Set(regionData.map(d => d.line_name))]
  let treeData = []
  let isFocusMode = false
  let titleText = `${loadRegion.value}大区｜车站客流负荷`
  let subtext = '色块体积 ∝ 负荷强度'

  // 1. 年份下钻视图
  if (drillLine.value && drillYear.value !== null) {
    const lineData = regionData.filter(d => d.line_name === drillLine.value)
    const yearData = lineData.find(d => d.stat_year === drillYear.value)
    if (!yearData) { drillYear.value = null; renderTreemap(data); return }
    isFocusMode = true
    treeData = [{ name: `${yearData.stat_year}年`, value: yearData.load_val }]
  } 
  // 2. 线路下钻视图
  else if (drillLine.value) {
    const lineData = regionData.filter(d => d.line_name === drillLine.value).sort((a, b) => a.stat_year - b.stat_year)
    if (lineData.length === 0) { drillLine.value = null; renderTreemap(data); return }
    treeData = lineData.map(d => ({ name: `${d.stat_year}年`, value: d.load_val }))
  } 
  // 3. 总览视图
  else {
    treeData = lineNames.map((line, li) => {
      const [light, deep] = TILE_PALETTE[li % TILE_PALETTE.length]
      const lineData = regionData.filter(d => d.line_name === line)
      const totalLoad = lineData.reduce((sum, d) => sum + d.load_val, 0)
      return {
        name: line,
        value: totalLoad,
        itemStyle: {
          color: glazeOverlay(echarts.color.lerp(0.55, [deep, light])),
          borderColor: 'rgba(255,255,255,0.2)',
          borderWidth: 1,
          shadowBlur: 12,
          shadowColor: 'rgba(0,0,0,0.4)',
          shadowOffsetY: 6,
          shadowOffsetX: 3,
        }
      }
    })
  }

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(12, 18, 32, 0.92)',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      textStyle: { color: '#e8eef8', fontSize: 13 },
      formatter: (params) => {
        const val = Number(params.value).toFixed(0)
        return `<strong>${params.name}</strong><br/>负荷强度: ${val}`
      }
    },
    series: [{
      type: 'treemap',
      data: treeData,
      left: 5, right: 5, top: 10, bottom: 10,
      roam: false,
      nodeClick: false,
      squareRatio: isFocusMode ? 1 : 0.72,
      breadcrumb: { show: false },
      label: {
        show: true,
        color: '#fff',
        fontSize: isFocusMode ? 28 : 13,
        fontWeight: 500,
        lineHeight: isFocusMode ? 38 : 18,
        align: 'center',
        textBorderColor: 'rgba(0,0,0,0.35)',
        textBorderWidth: 2,
        overflow: 'truncate',
        formatter: (p) => {
          const v = Number(p.value).toFixed(0)
          if (isFocusMode) return `${p.name}\n${v}`
          return `${p.name}\n${v}`
        }
      },
      itemStyle: {
        borderRadius: 12,
        borderColor: 'rgba(8,12,22,0.65)',
        borderWidth: 2,
        gapWidth: 4
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 20,
          shadowColor: 'rgba(64, 158, 255, 0.4)'
        }
      }
    }]
  }

  chart.setOption(option, true)
  chart.resize()

  // ===== 下钻点击事件绑定 =====
  chart.off('click')
  chart.on('click', (params) => {
    if (params.seriesType !== 'treemap') return
    const name = params.name
    if (!drillLine.value) {
      drillLine.value = name
      renderTreemap(data)
    } else if (drillLine.value && drillYear.value === null) {
      const year = parseInt(name.replace('年', ''))
      if (!isNaN(year)) {
        drillYear.value = year
        renderTreemap(data)
      }
    }
  })
}

// ===== 交互方法 =====
const goBack = () => {
  if (drillYear.value) {
    drillYear.value = null
    if (rawDataCache.value.length) renderTreemap(rawDataCache.value)
  } else if (drillLine.value) {
    drillLine.value = null
    if (rawDataCache.value.length) renderTreemap(rawDataCache.value)
  }
}

const handleRegionChange = () => {
  drillLine.value = null
  drillYear.value = null
  fetchTreemapData()
}

// ===== 数据缓存 =====
const rawDataCache = ref([])

// ===== 获取数据 =====
const fetchTreemapData = async () => {
  loading.value = true
  errorMsg.value = ''
  hasData.value = false
  try {
    const res = await axios.get(`${API_BASE}/investment/station_load_treemap`)
    if (res.data && Array.isArray(res.data) && res.data.length > 0) {
      rawDataCache.value = res.data
      hasData.value = true
      loading.value = false
      await nextTick()
      setTimeout(() => renderTreemap(res.data), 150)
    } else {
      errorMsg.value = '⚠️ 接口返回空数据'
      loading.value = false
    }
  } catch (error) {
    console.error('获取树图数据失败:', error)
    errorMsg.value = `❌ 请求失败: ${error.message}`
    loading.value = false
  }
}

// ===== 生命周期 =====
onMounted(() => {
  fetchTreemapData()
})

watch(() => props.year, () => {
  fetchTreemapData()
})

// 窗口自适应
window.addEventListener('resize', () => {
  if (chart) chart.resize()
})
</script>

<style scoped>
.treemap-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.controls {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-bottom: 8px;
}

.tiny-btn {
  padding: 2px 10px;
  font-size: 11px;
  height: 24px;
  border-radius: 12px;
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.7);
  border: 1px solid rgba(255,255,255,0.1);
  cursor: pointer;
}
.tiny-btn:hover { background: rgba(64, 158, 255, 0.2); color: #409EFF; }

.tiny-select {
  padding: 2px 6px;
  font-size: 11px;
  height: 24px;
  border-radius: 12px;
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.15);
  color: #fff;
  outline: none;
  cursor: pointer;
}

.chart-container-box {
  flex: 1;
  min-height: 0;
  position: relative;
  width: 100%;
}

.chart-box {
  width: 100%;
  height: 100%;
}

.loading-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: rgba(255,255,255,0.3);
  font-size: 14px;
}
.error { color: #F56C6C; }
.empty { color: #E6A23C; }
</style>