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
      
      <!-- ===== 第一行左：路网覆盖密度 ===== -->
      <div class="card-item">
        <div class="card-header">
          <div class="header-left">
            <h4>📊 路网覆盖密度排名</h4>
            <span class="formula">车站总数 / 总里程 × 100</span>
          </div>
          <span class="tag">座/百公里</span>
        </div>
        <div class="chart-wrap">
          <div ref="densityChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第一行右：单站投资集约度 ===== -->
      <div class="card-item">
        <div class="card-header">
          <div class="header-left">
            <h4>💰 单站投资集约度排名</h4>
            <span class="formula">总投资 / 车站总数</span>
          </div>
          <span class="tag">万元/座</span>
        </div>
        <div class="chart-wrap">
          <div ref="investChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第二行：运营时效指数（占满整行） ===== -->
      <div class="card-item card-full-row">
        <div class="card-header">
          <div class="header-left">
            <h4>⚡ 运营时效指数排名</h4>
            <span class="formula">总里程 / 运行时间 / 100</span>
          </div>
          <span class="tag">时效指数</span>
        </div>
        <div class="chart-wrap">
          <div ref="efficiencyChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第三行左：投资-时效散点图 ===== -->
      <div class="card-item">
        <div class="card-header">
          <h4>🎯 投资-时效散点图</h4>
          <span class="tag">气泡大小=时效指数</span>
        </div>
        <div class="chart-wrap">
          <div ref="scatterChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第三行右：雷达图 ===== -->
      <div class="card-item">
        <div class="card-header">
          <h4>📡 线路指标雷达图</h4>
          <span class="tag">三维对比</span>
        </div>
        <div class="chart-wrap">
          <div ref="radarChartRef" class="chart"></div>
        </div>
      </div>

      <!-- ===== 第四行：表格（占满整行） ===== -->
      <div class="card-item card-full-row">
        <div class="card-header">
          <h4>📋 线路明细数据</h4>
          <div class="header-right-tag">
            <span class="tag">共 {{ tableData.length }} 条线路</span>
            <span class="tag" style="color:#60a5fa;">点击表头排序</span>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th @click="sortBy('macro_region')">地域 ↕</th>
                <th @click="sortBy('city')">城市 ↕</th>
                <th @click="sortBy('station_total')">车站总数 ↕</th>
                <th @click="sortBy('total_mileage')">总里程(km) ↕</th>
                <th @click="sortBy('total_invest')">总投资(万元) ↕</th>
                <th @click="sortBy('oneway_runtime')">运行时间(h) ↕</th>
                <th @click="sortBy('路网覆盖密度')">路网覆盖密度 ↕</th>
                <th @click="sortBy('单站投资集约度')">单站投资集约度 ↕</th>
                <th @click="sortBy('线路运营时效指数')">运营时效指数 ↕</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in sortedTableData" :key="item.city">
                <td>{{ item.macro_region }}</td>
                <td><strong>{{ item.city }}</strong></td>
                <td>{{ item.station_total }}</td>
                <td>{{ item.total_mileage }}</td>
                <td>{{ item.total_invest }}</td>
                <td>{{ item.oneway_runtime }}</td>
                <td>
                  <span class="badge" :class="getBadgeClass(item['路网覆盖密度'], maxDensity)">
                    {{ item['路网覆盖密度'].toFixed(4) }}
                  </span>
                </td>
                <td>
                  <span class="badge" :class="getBadgeClass(item['单站投资集约度'], maxInvest)">
                    {{ item['单站投资集约度'].toFixed(2) }}
                  </span>
                </td>
                <td>
                  <span class="badge" :class="getBadgeClass(item['线路运营时效指数'], maxEfficiency)">
                    {{ item['线路运营时效指数'].toFixed(4) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, onBeforeUnmount, computed } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

// ============================================================
// 状态
// ============================================================
const loading = ref(true)
const selectedRegion = ref('全国')
const allData = ref([])
const filteredData = ref([])
const sortKey = ref('')
const sortAsc = ref(true)

// 图表refs
const densityChartRef = ref(null)
const investChartRef = ref(null)
const efficiencyChartRef = ref(null)
const scatterChartRef = ref(null)
const radarChartRef = ref(null)

// 图表实例
let densityChart = null
let investChart = null
let efficiencyChart = null
let scatterChart = null
let radarChart = null

const colors = ['#4fc3f7', '#81c784', '#ffb74d', '#f06292', '#ba68c8', '#4db6ac', '#7986cb', '#ff8a65']

// ================================================================
// 计算属性
// ================================================================
const tableData = computed(() => {
  if (selectedRegion.value === '全国') {
    return filteredData.value
  }
  return filteredData.value.filter(d => d.macro_region === selectedRegion.value)
})

const sortedTableData = computed(() => {
  const data = [...tableData.value]
  if (!sortKey.value) return data
  return data.sort((a, b) => {
    let valA = a[sortKey.value]
    let valB = b[sortKey.value]
    if (typeof valA === 'string') {
      return sortAsc.value ? valA.localeCompare(valB) : valB.localeCompare(valA)
    }
    return sortAsc.value ? valA - valB : valB - valA
  })
})

const maxDensity = computed(() => {
  if (!filteredData.value.length) return 1
  return Math.max(...filteredData.value.map(d => d['路网覆盖密度']))
})

const maxInvest = computed(() => {
  if (!filteredData.value.length) return 1
  return Math.max(...filteredData.value.map(d => d['单站投资集约度']))
})

const maxEfficiency = computed(() => {
  if (!filteredData.value.length) return 1
  return Math.max(...filteredData.value.map(d => d['线路运营时效指数']))
})

// ================================================================
// 工具函数
// ================================================================
const getBadgeClass = (val, max) => {
  const ratio = val / max
  if (ratio > 0.7) return 'badge-high'
  if (ratio > 0.4) return 'badge-mid'
  return 'badge-low'
}

const sortBy = (key) => {
  if (sortKey.value === key) {
    sortAsc.value = !sortAsc.value
  } else {
    sortKey.value = key
    sortAsc.value = true
  }
}

const fmtNum = (val, decimals = 2) => {
  if (val === undefined || val === null) return '--'
  return Number(val).toFixed(decimals)
}

// ================================================================
// 安全初始化ECharts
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

// ================================================================
// 渲染图表
// ================================================================
const renderCharts = () => {
  const data = selectedRegion.value === '全国' ? filteredData.value : filteredData.value.filter(d => d.macro_region === selectedRegion.value)
  if (!data.length) return

  const names = data.map(d => d.city)
  const density = data.map(d => d['路网覆盖密度'])
  const invest = data.map(d => d['单站投资集约度'])
  const efficiency = data.map(d => d['线路运营时效指数'])

  // ---- 1. 路网覆盖密度柱状图 ----
  safeInitECharts(densityChartRef.value, (el) => {
    if (densityChart) { densityChart.dispose(); densityChart = null }
    densityChart = echarts.init(el)
    densityChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 60, right: 20, top: 10, bottom: 40 },
      xAxis: { type: 'category', data: names, axisLabel: { color: 'rgba(255,255,255,0.5)', fontSize: 9, rotate: 25, interval: 0 } },
      yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      series: [{
        type: 'bar',
        data: density.map(v => ({
          value: v,
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#4fc3f7' }, { offset: 1, color: '#2196f3' }]), borderRadius: [4, 4, 0, 0] }
        })),
        barWidth: '50%'
      }]
    })
    densityChart.resize()
  })

  // ---- 2. 单站投资集约度柱状图 ----
  safeInitECharts(investChartRef.value, (el) => {
    if (investChart) { investChart.dispose(); investChart = null }
    investChart = echarts.init(el)
    investChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 60, right: 20, top: 10, bottom: 40 },
      xAxis: { type: 'category', data: names, axisLabel: { color: 'rgba(255,255,255,0.5)', fontSize: 9, rotate: 25, interval: 0 } },
      yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      series: [{
        type: 'bar',
        data: invest.map(v => ({
          value: v,
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#81c784' }, { offset: 1, color: '#4caf50' }]), borderRadius: [4, 4, 0, 0] }
        })),
        barWidth: '50%'
      }]
    })
    investChart.resize()
  })

  // ---- 3. 运营时效指数柱状图 ----
  safeInitECharts(efficiencyChartRef.value, (el) => {
    if (efficiencyChart) { efficiencyChart.dispose(); efficiencyChart = null }
    efficiencyChart = echarts.init(el)
    efficiencyChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 60, right: 20, top: 10, bottom: 40 },
      xAxis: { type: 'category', data: names, axisLabel: { color: 'rgba(255,255,255,0.5)', fontSize: 9, rotate: 25, interval: 0 } },
      yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      series: [{
        type: 'bar',
        data: efficiency.map(v => ({
          value: v,
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#ffb74d' }, { offset: 1, color: '#ff9800' }]), borderRadius: [4, 4, 0, 0] }
        })),
        barWidth: '50%'
      }]
    })
    efficiencyChart.resize()
  })

  // ---- 4. 投资-时效散点图 ----
  safeInitECharts(scatterChartRef.value, (el) => {
    if (scatterChart) { scatterChart.dispose(); scatterChart = null }
    scatterChart = echarts.init(el)
    const maxSpeed = Math.max(...efficiency) || 1
    const points = data.map((d, i) => ({
      value: [d['单站投资集约度'], d['路网覆盖密度'], d['线路运营时效指数']],
      name: d.city,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: colors[i % colors.length] },
          { offset: 1, color: colors[(i + 3) % colors.length] }
        ])
      }
    }))
    scatterChart.setOption({
      tooltip: {
        backgroundColor: 'rgba(10,14,26,0.9)',
        borderColor: 'rgba(255,255,255,0.1)',
        textStyle: { color: '#fff', fontSize: 12 },
        formatter: (p) => `${p.data.name}<br/>单站投资: ${p.data.value[0].toFixed(2)} 万元/座<br/>路网覆盖: ${p.data.value[1].toFixed(4)} 座/百公里<br/>时效指数: ${p.data.value[2].toFixed(4)}`
      },
      grid: { left: 70, right: 30, top: 20, bottom: 40 },
      xAxis: { name: '单站投资集约度', type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.4)' }, nameTextStyle: { color: 'rgba(255,255,255,0.3)', fontSize: 10 } },
      yAxis: { name: '路网覆盖密度', type: 'value', splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.4)' }, nameTextStyle: { color: 'rgba(255,255,255,0.3)', fontSize: 10 } },
      series: [{
        type: 'scatter',
        data: points,
        symbolSize: (data) => 8 + (data[2] / maxSpeed) * 20,
        itemStyle: { shadowBlur: 6, shadowColor: 'rgba(79,195,247,0.2)', opacity: 0.85 },
        label: { show: true, position: 'top', color: 'rgba(255,255,255,0.5)', fontSize: 9, formatter: (p) => p.data.name }
      }]
    })
    scatterChart.resize()
  })

  // ---- 5. 雷达图 ----
  safeInitECharts(radarChartRef.value, (el) => {
    if (radarChart) { radarChart.dispose(); radarChart = null }
    radarChart = echarts.init(el)
    const maxD = Math.max(...density) * 1.2 || 1
    const maxI = Math.max(...invest) * 1.2 || 1
    const maxE = Math.max(...efficiency) * 1.2 || 1
    const radarData = data.map((d, i) => ({
      name: d.city,
      value: [d['路网覆盖密度'], d['单站投资集约度'], d['线路运营时效指数']],
      lineStyle: { color: colors[i % colors.length], width: 2 },
      areaStyle: { color: colors[i % colors.length], opacity: 0.15 }
    }))
    radarChart.setOption({
      tooltip: {
        backgroundColor: 'rgba(10,14,26,0.9)',
        borderColor: 'rgba(255,255,255,0.1)',
        textStyle: { color: '#fff', fontSize: 12 }
      },
      legend: {
        data: names,
        type: 'scroll',
        bottom: 0,
        textStyle: { color: 'rgba(255,255,255,0.5)', fontSize: 9 },
        pageTextStyle: { color: 'rgba(255,255,255,0.3)' }
      },
      radar: {
        indicator: [
          { name: '路网覆盖密度', max: maxD },
          { name: '单站投资集约度', max: maxI },
          { name: '线路运营时效指数', max: maxE }
        ],
        shape: 'polygon',
        splitNumber: 4,
        radius: '60%',
        axisName: { color: 'rgba(255,255,255,0.5)', fontSize: 10 },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
        splitArea: { areaStyle: { color: ['rgba(79,195,247,0.02)', 'rgba(79,195,247,0.05)'] } },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } }
      },
      series: [{ type: 'radar', data: radarData }]
    })
    radarChart.resize()
  })
}

// ================================================================
// 数据加载
// ================================================================
const fetchData = async () => {
  loading.value = true
  try {
    const res = await axios.get(`${API_BASE}/regional_development?group=region`)
    if (res.data.code === 200) {
      const regionData = res.data.data
      const all = []
      Object.keys(regionData).forEach(key => {
        all.push(...regionData[key])
      })
      allData.value = all
      filteredData.value = all
    }
    loading.value = false
    await nextTick()
    setTimeout(renderCharts, 300)
  } catch (error) {
    console.error('数据加载失败:', error)
    loading.value = false
  }
}

// ================================================================
// 交互
// ================================================================
const onRegionChange = () => {
  filteredData.value = selectedRegion.value === '全国' ? allData.value : allData.value.filter(d => d.macro_region === selectedRegion.value)
  setTimeout(renderCharts, 200)
}

const resetRegion = () => {
  selectedRegion.value = '全国'
  onRegionChange()
}

// ================================================================
// 窗口自适应
// ================================================================
const handleResize = () => {
  const charts = [densityChart, investChart, efficiencyChart, scatterChart, radarChart]
  charts.forEach(chart => { if (chart) chart.resize() })
}

// ================================================================
// 生命周期
// ================================================================
onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  const charts = [densityChart, investChart, efficiencyChart, scatterChart, radarChart]
  charts.forEach(chart => { if (chart) { chart.dispose(); chart = null } })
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

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr 1fr 1.6fr;
  gap: 10px;
  flex: 1;
  min-height: 500px;
}

.card-item {
  background: rgba(255,255,255,0.04);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.06);
  box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  padding: 10px 12px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.card-full-row {
  grid-column: 1 / 3;
  min-height: 0;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4px;
  flex-shrink: 0;
}
.card-header h4 { margin: 0; color: #fff; font-size: 12px; }
.header-right-tag { display: flex; gap: 4px; align-items: center; }

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.formula {
  font-size: 9px;
  color: rgba(255,255,255,0.25);
  background: rgba(255,255,255,0.04);
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid rgba(255,255,255,0.04);
  font-family: 'Courier New', monospace;
  white-space: nowrap;
}

.tag {
  padding: 1px 8px;
  border-radius: 12px;
  font-size: 9px;
  color: rgba(255,255,255,0.4);
  border: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
  white-space: nowrap;
}

.chart-wrap {
  flex: 1;
  min-height: 0;
  position: relative;
}

.chart {
  width: 100%;
  height: 100%;
  min-height: 100px;
}

.table-wrap {
  flex: 1;
  overflow: auto;
  min-height: 0;
}
.table-wrap::-webkit-scrollbar {
  width: 4px;
  height: 4px;
}
.table-wrap::-webkit-scrollbar-track { background: rgba(255,255,255,0.02); }
.table-wrap::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 4px; }

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
}
.data-table th {
  text-align: left;
  padding: 4px 8px;
  font-weight: 600;
  color: rgba(255,255,255,0.35);
  font-size: 9px;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  position: sticky;
  top: 0;
  background: rgba(10,14,26,0.95);
  z-index: 2;
  cursor: pointer;
  white-space: nowrap;
}
.data-table th:hover { color: rgba(255,255,255,0.7); }
.data-table td {
  padding: 3px 8px;
  border-bottom: 1px solid rgba(255,255,255,0.03);
  color: rgba(255,255,255,0.7);
  white-space: nowrap;
}
.data-table tbody tr:hover td { background: rgba(255,255,255,0.03); }
.data-table td strong { color: rgba(255,255,255,0.9); }

.badge {
  display: inline-block;
  padding: 1px 6px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 600;
}
.badge-high { background: rgba(79,195,247,0.15); color: #4fc3f7; }
.badge-mid { background: rgba(255,183,77,0.15); color: #ffb74d; }
.badge-low { background: rgba(129,199,132,0.15); color: #81c784; }

@media (max-width: 1200px) {
  .dashboard-grid {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto;
  }
  .card-full-row { grid-column: 1 / 3; }
}
@media (max-width: 768px) {
  .dashboard { padding: 8px; }
  .header-row { flex-direction: column; align-items: flex-start; gap: 8px; }
  .dashboard-grid { grid-template-columns: 1fr; }
  .card-full-row { grid-column: 1 / 2; min-height: 300px; }
  .data-table { font-size: 11px; }
  .data-table th, .data-table td { padding: 4px 6px; }
}
</style>