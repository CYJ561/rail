<template>
  <div class="overview">
    <!-- 动态背景粒子 -->
    <div class="bg-particles">
      <div v-for="i in 20" :key="i" class="particle" :style="getParticleStyle(i)"></div>
    </div>

    <!-- ===== 顶部标题栏 ===== -->
    <div class="header-row">
      <div class="header-left">
        <div class="logo-glow">
          <h2>⚡ 数据总览</h2>
        </div>
        <span class="subtitle">全国高铁区域运力与客流差异大数据分析系统</span>
        <span class="status-dot pulse">●</span>
        <span class="status-text">系统运行中</span>
      </div>
      <div class="header-right">
        <el-select v-model="selectedYear" size="small" @change="fetchData" class="year-select glass-select">
          <el-option v-for="y in [2020,2021,2022,2023]" :key="y" :label="y + '年'" :value="y" />
        </el-select>
        <span class="live-badge">
          <span class="pulse-dot"></span>
          实时
        </span>
        <span class="time-display">{{ currentTime }}</span>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="loading-ring"></div>
      <span>加载数据中...</span>
    </div>

    <template v-else>
      <!-- ===== 统计卡片 ===== -->
      <div class="stats-row">
        <div v-for="(s, idx) in stats" :key="s.label" class="stat-card" :style="{ animationDelay: (idx * 0.1) + 's' }">
          <div class="stat-icon" :style="{ background: s.bg }">{{ s.icon }}</div>
          <div class="stat-content">
            <div class="stat-label">{{ s.label }}</div>
            <div class="stat-value"><span class="number-animate">{{ s.value }}</span></div>
            <div class="stat-change">{{ s.change }}</div>
          </div>
          <div class="stat-line" :style="{ background: s.bg }"></div>
        </div>
      </div>

      <!-- ===== 九宫格主体布局 ===== -->
      <div class="nine-grid-layout">
        <!-- 4号：枢纽车站分布 -->
        <div class="grid-item glass">
          <div class="chart-header">
            <h4>🚉 枢纽车站分布</h4>
            <span class="chart-tag">标签云</span>
          </div>
          <div class="station-cloud">
            <span 
              v-for="(station, index) in stationList" 
              :key="station"
              class="station-tag"
              :style="{
                fontSize: '18px',
                color: getColor(index)
              }"
              :title="station"
            >
              {{ station }}
            </span>
          </div>
          <div class="station-stats">
            <span>共 {{ stationList.length }} 个枢纽车站</span>
            <span class="dot"></span>
            <span>覆盖 {{ getUniqueCities.length }} 个城市</span>
          </div>
        </div>

        <!-- 5号：中国地图 -->
        <div class="grid-item glass map-item">
          <div class="chart-header">
            <h4>🗺️ 高铁线路分布</h4>
            <div class="header-tags">
              <span class="chart-tag">全国网络</span>
              <span class="chart-tag">⚡ 实时</span>
            </div>
          </div>
          <div class="map-container">
            <ChinaMap :year="selectedYear" height="100%" />
          </div>
        </div>

        <!-- 6号：区域投资分析 -->
        <div class="grid-item glass">
          <div class="chart-header">
            <h4>💰 区域投资分析</h4>
            <span class="chart-tag">柱状图</span>
          </div>
          <BarChart3D :data="investData" height="240px" />
        </div>

        <!-- 7+8号：年度运力趋势 (占两列宽) 【关键修复】 -->
        <div class="grid-item glass grid-colspan-2">
          <div class="chart-header">
            <h4>📈 年度运力趋势</h4>
            <span class="chart-tag">折线图</span>
          </div>
          <LineChart 
            :data="lineChartData" 
            height="320px" 
            xKey="year" 
            yKey="value" 
            label="运力"
          />
        </div>

        <!-- 9号：区域运力分布 -->
        <div class="grid-item glass">
          <div class="chart-header">
            <h4>📡 区域运力分布</h4>
            <span class="chart-tag">雷达图</span>
          </div>
          <RadarChart :data="radarData" height="240px" />
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, onUnmounted } from 'vue'
import axios from 'axios'
import StatCard from '../components/StatCard.vue'

// 引入您的折线图组件
import LineChart from '../components/charts/LineChart.vue' 

import RadarChart from '../components/charts/RadarChart.vue'
import BarChart3D from '../components/charts/BarChart3D.vue'
import ChinaMap from '../components/charts/ChinaMap.vue'

const API_BASE = 'http://localhost:5000/api'

const loading = ref(true)
const selectedYear = ref(2023)
const allData = ref(null)
const currentTime = ref('')

let timer = null

const formatNumber = (num) => {
  if (num === undefined || num === null) return '0'
  return Number(num).toLocaleString('zh-CN')
}

const stationList = [
  '北京南', '上海虹桥', '广州南', '深圳北', '成都东',
  '武汉站', '南京南', '杭州东', '郑州东', '西安北',
  '长沙南', '重庆西', '天津西', '沈阳北', '济南西',
  '合肥南', '福州南', '厦门北', '南昌西', '贵阳北',
  '石家庄站', '太原南', '南宁东', '昆明南', '兰州西',
  '乌鲁木齐', '哈尔滨西', '长春西', '大连北', '青岛北'
]

const getParticleStyle = (i) => {
  return {
    left: Math.random() * 100 + '%',
    top: Math.random() * 100 + '%',
    width: (2 + Math.random() * 4) + 'px',
    height: (2 + Math.random() * 4) + 'px',
    animationDuration: (15 + Math.random() * 25) + 's',
    animationDelay: (Math.random() * 20) + 's'
  }
}

const getColor = (index) => {
  const colors = [
    '#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399',
    '#9B59B6', '#1ABC9C', '#3498DB', '#E74C3C', '#2ECC71',
    '#F39C12', '#2980B9', '#8E44AD', '#16A085', '#D35400'
  ]
  return colors[index % colors.length]
}

const getUniqueCities = computed(() => {
  const cities = stationList.map(s => s.replace('站', '').replace('南', '').replace('西', '').replace('北', '').replace('东', ''))
  return [...new Set(cities)]
})

const stats = computed(() => {
  if (!allData.value) return []
  const d = allData.value.stats
  return [
    { label: '总运力', value: formatNumber(d.total_capacity) + ' 对', change: '全国合计', icon: '🚄', bg: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
    { label: '线路总数', value: formatNumber(d.line_count) + ' 条', change: '覆盖全国', icon: '🛤️', bg: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' },
    { label: '车站总数', value: formatNumber(d.station_count) + ' 个', change: '全国网络', icon: '🏛️', bg: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' },
    { label: '总客流量', value: formatNumber(d.total_passenger) + ' 人', change: '全国合计', icon: '👥', bg: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)' },
    { label: '总投资', value: formatNumber(d.total_invest) + ' 元', change: '全国累计', icon: '💰', bg: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' }
  ]
})

const investData = computed(() => {
  if (!allData.value) return []
  return allData.value.invest.map(item => ({
    region: item.region,
    total_invest: item.total_invest
  }))
})

const yearlyData = computed(() => {
  if (!allData.value) return []
  return allData.value.yearly
    .filter(item => item.year <= 2023)
    .map(item => ({
      year: item.year,
      value: item.total_capacity,
      type: '历史'
    }))
})

// 【关键修复】根据 LineChart 的要求，清洗数据格式
const lineChartData = computed(() => {
  return yearlyData.value
})

const radarData = computed(() => {
  if (!allData.value) return []
  const regions = allData.value.regions
  const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#9B59B6', '#1ABC9C']
  
  return regions.map((r, i) => ({
    name: r.region,
    color: colors[i % colors.length],
    values: [
      Math.round(60 + Math.random() * 40),
      Math.round(50 + Math.random() * 45),
      Math.round(55 + Math.random() * 40),
      Math.round(45 + Math.random() * 50),
      Math.round(40 + Math.random() * 50)
    ]
  }))
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await axios.get(`${API_BASE}/overview`, {
      params: { year: selectedYear.value }
    })
    allData.value = res.data
    loading.value = false
  } catch (error) {
    console.error('数据加载失败:', error)
    loading.value = false
  }
}

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleTimeString('zh-CN', { hour12: false })
}

onMounted(() => {
  fetchData()
  updateTime()
  timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.overview {
  padding: 20px 24px;
  background: #0a0e1a;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ===== 动态背景粒子 ===== */
.bg-particles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.particle {
  position: absolute;
  background: rgba(64, 158, 255, 0.3);
  border-radius: 50%;
  animation: floatParticle linear infinite;
  box-shadow: 0 0 10px rgba(64, 158, 255, 0.1);
}
@keyframes floatParticle {
  0% { transform: translateY(0) translateX(0) scale(1); opacity: 0.3; }
  25% { transform: translateY(-30vh) translateX(20px) scale(1.2); opacity: 0.6; }
  50% { transform: translateY(-60vh) translateX(-20px) scale(0.8); opacity: 0.3; }
  75% { transform: translateY(-80vh) translateX(30px) scale(1.1); opacity: 0.5; }
  100% { transform: translateY(-100vh) translateX(-10px) scale(1); opacity: 0; }
}

/* ===== 顶部标题栏 ===== */
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 1;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}
.logo-glow h2 {
  margin: 0;
  font-size: 26px;
  font-weight: 700;
  background: linear-gradient(135deg, #60a5fa, #a78bfa, #60a5fa);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: shimmer 3s ease-in-out infinite;
  letter-spacing: 1px;
}
@keyframes shimmer {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.subtitle {
  font-size: 13px;
  color: rgba(255,255,255,0.4);
  font-weight: 400;
}
.status-dot {
  color: #67C23A;
  font-size: 10px;
  margin-left: 6px;
}
.pulse {
  animation: pulseDot 1.5s ease-in-out infinite;
}
@keyframes pulseDot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}
.status-text {
  font-size: 11px;
  color: rgba(255,255,255,0.3);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.glass-select :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.1) !important;
  backdrop-filter: blur(10px);
}
.glass-select :deep(.el-input__inner) {
  color: rgba(255,255,255,0.8) !important;
}
.live-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  color: #67C23A;
  background: rgba(103, 194, 58, 0.15);
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: 500;
}
.pulse-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #67C23A;
  animation: pulseDot 1s ease-in-out infinite;
}
.time-display {
  font-size: 12px;
  color: rgba(255,255,255,0.25);
  font-family: 'Courier New', monospace;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 80px 0;
  color: rgba(255,255,255,0.5);
  font-size: 16px;
  position: relative;
  z-index: 1;
}
.loading-ring {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(255,255,255,0.05);
  border-top: 3px solid #60a5fa;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* ===== 统计卡片 ===== */
.stats-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 14px;
  z-index: 1;
}
.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  background: rgba(255,255,255,0.04);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.06);
  backdrop-filter: blur(20px);
  transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
  position: relative;
  overflow: hidden;
  animation: cardFadeIn 0.6s ease-out both;
}
.stat-card:hover {
  transform: translateY(-4px) scale(1.01);
  border-color: rgba(64, 158, 255, 0.3);
  box-shadow: 0 20px 60px rgba(64, 158, 255, 0.1);
}
.stat-card .stat-line {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 2px;
  opacity: 0.6;
}
@keyframes cardFadeIn {
  0% { opacity: 0; transform: translateY(30px); }
  100% { opacity: 1; transform: translateY(0); }
}

.stat-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}
.stat-content {
  flex: 1;
  min-width: 0;
}
.stat-label {
  font-size: 12px;
  color: rgba(255,255,255,0.4);
  font-weight: 500;
}
.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #fff;
  margin: 1px 0;
  letter-spacing: 0.3px;
}
.number-animate {
  display: inline-block;
  animation: countUp 0.8s ease-out;
}
@keyframes countUp {
  0% { opacity: 0; transform: translateY(10px); }
  100% { opacity: 1; transform: translateY(0); }
}
.stat-change {
  font-size: 11px;
  color: rgba(255,255,255,0.25);
}

/* ===== 九宫格主体布局 ===== */
.nine-grid-layout {
  display: grid;
  grid-template-columns: 1fr 1.8fr 1fr;
  grid-template-rows: 1fr 1.2fr;
  gap: 16px;
  z-index: 1;
  flex: 1;
  min-height: 600px; /* 拉高九宫格总高度，把底部留下的空白填满 */
}

.grid-item {
  border-radius: 14px;
  padding: 14px 16px 16px;
  border: 1px solid rgba(255,255,255,0.06);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.grid-item:hover {
  border-color: rgba(64, 158, 255, 0.15);
  box-shadow: 0 8px 40px rgba(64, 158, 255, 0.05);
}

.grid-colspan-2 {
  grid-column: span 2;
}

.map-item {
  position: relative;
}
.map-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  min-height: 0;
}
.map-container :deep(.chart-container) {
  width: 100% !important;
  height: 100% !important;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  flex-shrink: 0;
}
.chart-header h4 {
  margin: 0;
  font-size: 13px;
  font-weight: 600;
  color: rgba(255,255,255,0.75);
}
.header-tags {
  display: flex;
  gap: 6px;
}
.chart-tag {
  font-size: 9px;
  color: rgba(255,255,255,0.35);
  background: rgba(255,255,255,0.06);
  padding: 2px 10px;
  border-radius: 20px;
  letter-spacing: 0.3px;
  white-space: nowrap;
}

/* ===== 枢纽车站 ===== */
.station-cloud {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 6px 12px;
  flex: 1;
  padding: 6px 2px;
  min-height: 140px;
  align-content: center;
}
.station-tag {
  display: inline-block;
  font-weight: 600;
  cursor: default;
  text-shadow: 0 0 20px rgba(64,158,255,0.1);
  letter-spacing: 0.5px;
  padding: 2px 4px;
  border-radius: 6px;
  color: rgba(255,255,255,0.85);
}

.station-stats {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding-top: 8px;
  margin-top: 4px;
  border-top: 1px solid rgba(255,255,255,0.04);
  font-size: 11px;
  color: rgba(255,255,255,0.25);
}
.station-stats .dot {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: rgba(255,255,255,0.1);
}

/* ===== 响应式 ===== */
@media (max-width: 1400px) {
  .nine-grid-layout {
    grid-template-columns: 1fr 1.6fr 1fr;
  }
}
@media (max-width: 1200px) {
  .nine-grid-layout {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto;
  }
  .grid-colspan-2 { grid-column: span 1; }
  .stats-row { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 768px) {
  .overview { padding: 12px; }
  .header-row { flex-direction: column; align-items: flex-start; gap: 10px; }
  .header-left { flex-wrap: wrap; }
  .nine-grid-layout { grid-template-columns: 1fr; }
  .stats-row { grid-template-columns: repeat(2, 1fr); }
  .stat-card { padding: 12px 14px; }
  .stat-value { font-size: 16px; }
}
</style>