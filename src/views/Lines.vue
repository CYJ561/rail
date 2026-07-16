<template>
  <div class="dashboard-sdma">
    <!-- ===== 动态背景粒子 ===== -->
    <div class="bg-particles">
      <div v-for="i in 20" :key="i" class="particle" :style="getParticleStyle(i)"></div>
    </div>

    <!-- ===== 头部 ===== -->
    <header class="header">
      <span class="badge">⚖️ 运力与客流匹配分析</span>
    </header>

    <!-- ===== 公式展示栏 ===== -->
    <div class="formula-bar">
      <div class="formula-item">
        <span class="formula-label">运力密度</span>
        <span class="formula-expr">(列车对数 × 365) / 总里程</span>
        <span class="formula-unit">对/(公里·年)</span>
      </div>
      <div class="formula-divider"></div>
      <div class="formula-item">
        <span class="formula-label">客流密度</span>
        <span class="formula-expr">总客流量 / 总里程</span>
        <span class="formula-unit">人次/(公里·年)</span>
      </div>
      <div class="formula-divider"></div>
      <div class="formula-item">
        <span class="formula-label">单列载客量</span>
        <span class="formula-expr">总客流量 / (列车对数 × 365)</span>
        <span class="formula-unit">人次/列</span>
      </div>
      <div class="formula-divider"></div>
      <div class="formula-item">
        <span class="formula-label">供需匹配度</span>
        <span class="formula-expr">客流密度 / 运力密度</span>
        <span class="formula-unit">比值</span>
      </div>
    </div>

    <!-- ===== 图表区域 3列布局 ===== -->
    <div class="charts-grid">
      <!-- 第一行：柱状图、环形饼图、雷达图 -->
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#5b7fff;"></span>各大区三项指标柱状对比</div>
        <div ref="barRef" class="chart-container"></div>
      </div>
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#f56c6c;"></span>各大区域客流密度占比</div>
        <div ref="pieRef" class="chart-container"></div>
      </div>
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#7c5cfc;"></span>大区综合指标雷达图</div>
        <div ref="radarRef" class="chart-container"></div>
      </div>

      <!-- 第二行：面积折线图、气泡散点图、箱线图 -->
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#3db8a0;"></span>指标趋势面积折线图</div>
        <div ref="lineRef" class="chart-container"></div>
      </div>
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#f0a050;"></span>运力‑客流相关性气泡图</div>
        <div ref="scatterRef" class="chart-container"></div>
      </div>
      <div class="chart-panel">
        <div class="chart-title"><span class="dot" style="background:#e88a6e;"></span>各项指标分布箱线图</div>
        <div ref="boxplotRef" class="chart-container"></div>
      </div>

      <!-- 第三行：热力图（大区‑指标） -->
      <div class="chart-panel chart-panel-full">
        <div class="chart-title"><span class="dot" style="background:#5db5c4;"></span>大区‑指标热力图（标准化 0-10）</div>
        <div ref="heatmapRef" class="chart-container" style="height:340px;"></div>
      </div>
    </div>

    <!-- ===== 底部排名表格 ===== -->
    <div class="bottom-panel">
      <div class="panel-header">
        <span class="panel-title">📋 各大区综合指标排名</span>
        <span class="panel-badge">共 <strong>{{ regionCount }}</strong> 个区域</span>
      </div>
      <div class="table-wrapper">
        <table class="rank-table">
          <thead>
            <tr>
              <th>排名</th>
              <th>大区</th>
              <th>运力密度</th>
              <th>客流密度</th>
              <th>单列载客量</th>
              <th>供需匹配度</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, idx) in rankList" :key="item.macroRegion">
              <td><span class="rank-badge" :class="getRankClass(idx)">{{ idx + 1 }}</span></td>
              <td><strong>{{ item.macroRegion }}</strong></td>
              <td>{{ item.capacityDensity }}</td>
              <td>{{ item.passengerDensity }}</td>
              <td>{{ item.avgPassPerTrain }}</td>
              <td>{{ getMatchRatio(item) }}</td>
              <td><span class="match-tag" :class="getMatchClass(item)">{{ getMatchLabel(item) }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import axios from 'axios';

const API_BASE = 'http://localhost:5000/api';

// ==================== 模板引用 ====================
const barRef = ref(null);
const pieRef = ref(null);
const radarRef = ref(null);
const lineRef = ref(null);
const scatterRef = ref(null);
const boxplotRef = ref(null);
const heatmapRef = ref(null);

// ==================== 统计数据 ====================
const regionCount = ref(0);
const rankList = ref([]);

// ==================== 图表实例管理 ====================
let barChart, pieChart, radarChart, lineChart, scatterChart, boxplotChart, heatmapChart;
const allCharts = () => [barChart, pieChart, radarChart, lineChart, scatterChart, boxplotChart, heatmapChart].filter(Boolean);

// 调色板
const PALETTE = ['#5b7fff', '#f56c6c', '#3db8a0', '#f0a050', '#7c5cfc', '#5db5c4', '#e88a6e', '#91b859'];

// ================================================================
// 背景粒子
// ================================================================
const getParticleStyle = (i) => {
  return {
    left: Math.random() * 100 + '%',
    top: Math.random() * 100 + '%',
    width: (2 + Math.random() * 4) + 'px',
    height: (2 + Math.random() * 4) + 'px',
    animationDuration: (15 + Math.random() * 25) + 's',
    animationDelay: (Math.random() * 20) + 's'
  };
};

// ================================================================
// 工具函数
// ================================================================
const fmtNum = (val, decimals = 4) => Number(val).toFixed(decimals);

const getMatchRatio = (item) => {
  const ratio = item.passengerDensity / Math.max(item.capacityDensity, 0.0001);
  return ratio.toFixed(3);
};

const getRankClass = (idx) => {
  if (idx === 0) return 'rank-1';
  if (idx === 1) return 'rank-2';
  if (idx === 2) return 'rank-3';
  return 'rank-other';
};

const getMatchClass = (item) => {
  const ratio = item.passengerDensity / Math.max(item.capacityDensity, 0.0001);
  if (ratio > 1.08) return 'match-over';
  if (ratio > 1.03) return 'match-warn';
  if (ratio < 0.92) return 'match-warn';
  return 'match-good';
};

const getMatchLabel = (item) => {
  const ratio = item.passengerDensity / Math.max(item.capacityDensity, 0.0001);
  if (ratio > 1.08) return '供不应求';
  if (ratio > 1.03) return '略紧';
  if (ratio < 0.92) return '供过于求';
  return '平衡';
};

// ==================== 数据预处理 ====================
const updateRanking = (dataList) => {
  const sorted = [...dataList].sort((a, b) => b.passengerDensity - a.passengerDensity);
  regionCount.value = dataList.length;
  rankList.value = sorted.map(item => ({
    ...item,
    capacityDensity: fmtNum(item.capacityDensity, 4),
    passengerDensity: fmtNum(item.passengerDensity, 4),
    avgPassPerTrain: fmtNum(item.avgPassPerTrain, 1),
  }));
};

// ==================== 图表初始化 ====================
const initCharts = (dataList) => {
  const regionNames = dataList.map(d => d.macroRegion);
  const capData = dataList.map(d => d.capacityDensity);
  const pasData = dataList.map(d => d.passengerDensity);
  const trainData = dataList.map(d => d.avgPassPerTrain);

  // ---- 1. 柱状图 ----
  if (barRef.value) {
    if (barChart) barChart.dispose();
    barChart = echarts.init(barRef.value);
    barChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: ['年度运力密度', '客流密度', '单列载客量'], bottom: 0, textStyle: { fontSize: 11, color: 'rgba(255,255,255,0.5)' } },
      grid: { left: 45, right: 20, top: 10, bottom: 35 },
      xAxis: { type: 'category', data: regionNames, axisTick: { show: false }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed', color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.3)' } },
      series: [
        { name: '年度运力密度', type: 'bar', data: capData, itemStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#7b9aff'},{offset:1,color:'#5b7fff'}]), borderRadius: [6,6,0,0] }, barWidth: '22%' },
        { name: '客流密度', type: 'bar', data: pasData, itemStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#f98b8b'},{offset:1,color:'#f56c6c'}]), borderRadius: [6,6,0,0] }, barWidth: '22%' },
        { name: '单列载客量', type: 'bar', data: trainData, itemStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#5dccb5'},{offset:1,color:'#3db8a0'}]), borderRadius: [6,6,0,0] }, barWidth: '22%' }
      ]
    });
  }

  // ---- 2. 环形饼图 ----
  if (pieRef.value) {
    if (pieChart) pieChart.dispose();
    pieChart = echarts.init(pieRef.value);
    const pieData = dataList.map((item, i) => ({ name: item.macroRegion, value: item.passengerDensity, itemStyle: { color: PALETTE[i] } }));
    const totalPas = pasData.reduce((a,b)=>a+b,0);
    pieChart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      graphic: [{ type: 'text', left: 'center', top: '44%', style: { text: '总客流密度\n' + fmtNum(totalPas,4), textAlign:'center', fontSize:13, fontWeight:700, lineHeight:20, fill: '#e2e8f0' } }],
      series: [{ type: 'pie', radius: ['52%','78%'], center: ['50%','48%'], itemStyle: { borderRadius:5, borderColor:'rgba(255,255,255,0.1)', borderWidth:2 }, label: { show:true, formatter:'{b}\n{d}%', fontSize:11, color: 'rgba(255,255,255,0.7)' }, emphasis: { scaleSize:8 }, data: pieData }]
    });
  }

  // ---- 3. 雷达图 ----
  if (radarRef.value) {
    if (radarChart) radarChart.dispose();
    radarChart = echarts.init(radarRef.value);
    const allCap = dataList.map(d => d.capacityDensity);
    const allPas = dataList.map(d => d.passengerDensity);
    const allTrain = dataList.map(d => d.avgPassPerTrain);
    const maxCap = Math.max(...allCap), minCap = Math.min(...allCap);
    const maxPas = Math.max(...allPas), minPas = Math.min(...allPas);
    const maxTrain = Math.max(...allTrain), minTrain = Math.min(...allTrain);
    const normalize = (val, max, min) => (max - min === 0) ? 1 : (val - min) / (max - min);
    const radarSeries = dataList.map((item, idx) => ({
      name: item.macroRegion,
      value: [
        normalize(item.capacityDensity, maxCap, minCap),
        normalize(item.passengerDensity, maxPas, minPas),
        normalize(item.avgPassPerTrain, maxTrain, minTrain)
      ],
      lineStyle: { color: PALETTE[idx % PALETTE.length], width: 2 },
      areaStyle: { color: PALETTE[idx % PALETTE.length] + '30' },
      symbol: 'circle',
      symbolSize: 5,
      itemStyle: { color: PALETTE[idx % PALETTE.length] }
    }));
    radarChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { data: regionNames, bottom: 0, textStyle: { fontSize: 10, color: 'rgba(255,255,255,0.5)' } },
      radar: {
        indicator: [
          { name: '运力密度', max: 1 },
          { name: '客流密度', max: 1 },
          { name: '单列载客量', max: 1 }
        ],
        center: ['50%', '50%'],
        radius: '65%',
        splitArea: { areaStyle: { color: ['rgba(255,255,255,0.02)', 'rgba(255,255,255,0.05)'] } },
        axisName: { color: 'rgba(255,255,255,0.5)' }
      },
      series: [{ type: 'radar', data: radarSeries }]
    });
  }

  // ---- 4. 面积折线图 ----
  if (lineRef.value) {
    if (lineChart) lineChart.dispose();
    lineChart = echarts.init(lineRef.value);
    lineChart.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: ['年度运力密度', '客流密度', '单列载客量'], bottom: 0, textStyle: { fontSize: 11, color: 'rgba(255,255,255,0.5)' } },
      grid: { left: 45, right: 25, top: 10, bottom: 35 },
      xAxis: { type: 'category', data: regionNames, boundaryGap: false, axisTick: { show: false }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed', color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.3)' } },
      series: [
        { name: '年度运力密度', type: 'line', smooth: true, symbol: 'circle', symbolSize: 7, data: capData, lineStyle: { color: '#5b7fff', width: 2.5 }, itemStyle: { color: '#5b7fff' }, areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1, [{ offset:0, color:'rgba(91,127,255,0.22)' },{ offset:1, color:'rgba(91,127,255,0.01)' }]) } },
        { name: '客流密度', type: 'line', smooth: true, symbol: 'diamond', symbolSize: 8, data: pasData, lineStyle: { color: '#f56c6c', width: 2.5 }, itemStyle: { color: '#f56c6c' }, areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1, [{ offset:0, color:'rgba(245,108,108,0.20)' },{ offset:1, color:'rgba(245,108,108,0.01)' }]) } },
        { name: '单列载客量', type: 'line', smooth: true, symbol: 'triangle', symbolSize: 9, data: trainData, lineStyle: { color: '#3db8a0', width: 2.5, type: 'dashed' }, itemStyle: { color: '#3db8a0' }, areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1, [{ offset:0, color:'rgba(61,184,160,0.18)' },{ offset:1, color:'rgba(61,184,160,0.01)' }]) } }
      ]
    });
  }

  // ---- 5. 气泡散点图 ----
  if (scatterRef.value) {
    if (scatterChart) scatterChart.dispose();
    scatterChart = echarts.init(scatterRef.value);
    const trainMin = Math.min(...trainData), trainMax = Math.max(...trainData);
    const bubbleData = dataList.map((item, i) => {
      const normalized = trainMax > trainMin ? (item.avgPassPerTrain - trainMin) / (trainMax - trainMin) : 0.5;
      const size = 8 + normalized * 26;
      return {
        name: item.macroRegion,
        value: [item.capacityDensity, item.passengerDensity, item.avgPassPerTrain],
        symbolSize: Math.round(size),
        itemStyle: { color: PALETTE[i], shadowBlur: 8, shadowColor: 'rgba(0,0,0,0.15)', opacity: 0.88 }
      };
    });
    scatterChart.setOption({
      tooltip: { trigger: 'item', formatter: (params) => `${params.data.name}<br/>运力密度：${fmtNum(params.data.value[0],6)}<br/>客流密度：${fmtNum(params.data.value[1],6)}<br/>单列载客量：${params.data.value[2]}` },
      grid: { left: 52, right: 30, top: 10, bottom: 32 },
      xAxis: { name: '年度运力供给密度', type: 'value', splitLine: { lineStyle: { type: 'dashed', color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.3)' }, nameTextStyle: { color: 'rgba(255,255,255,0.3)' } },
      yAxis: { name: '客流需求密度', type: 'value', splitLine: { lineStyle: { type: 'dashed', color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.3)' }, nameTextStyle: { color: 'rgba(255,255,255,0.3)' } },
      series: [
        { type: 'scatter', data: bubbleData, emphasis: { label: { show: true, formatter: '{b}', position: 'top', color: 'rgba(255,255,255,0.7)' } } },
        { type: 'line', symbol: 'none', lineStyle: { color: 'rgba(255,255,255,0.1)', type: 'dashed', width: 1.5 }, data: (() => { const allVals = [...capData, ...pasData]; const minV = Math.min(...allVals)*0.85; const maxV = Math.max(...allVals)*1.12; return [[minV,minV],[maxV,maxV]]; })(), silent: true, z:0 }
      ]
    });
  }

  // ---- 6. 箱线图 ----
  if (boxplotRef.value) {
    if (boxplotChart) boxplotChart.dispose();
    boxplotChart = echarts.init(boxplotRef.value);
    const prepareBoxData = (arr) => {
      const sorted = [...arr].sort((a,b)=>a-b);
      const n = sorted.length;
      const min = sorted[0], max = sorted[n-1];
      const q1 = sorted[Math.floor(n*0.25)], median = sorted[Math.floor(n*0.5)], q3 = sorted[Math.floor(n*0.75)];
      return [min, q1, median, q3, max];
    };
    const boxCap = prepareBoxData(capData);
    const boxPas = prepareBoxData(pasData);
    const boxTrain = prepareBoxData(trainData);
    boxplotChart.setOption({
      tooltip: { trigger: 'item' },
      xAxis: { type: 'category', data: ['年度运力密度', '客流密度', '单列载客量'], axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      yAxis: { type: 'value', splitLine: { lineStyle: { type: 'dashed', color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: 'rgba(255,255,255,0.3)' } },
      series: [{
        type: 'boxplot',
        data: [boxCap, boxPas, boxTrain],
        itemStyle: { color: '#5b7fff', borderColor: '#5b7fff' },
        boxWidth: [15, 30]
      }]
    });
  }

  // ---- 7. 热力图 ----
  if (heatmapRef.value) {
    if (heatmapChart) heatmapChart.dispose();
    heatmapChart = echarts.init(heatmapRef.value);
    const indicators = ['运力密度', '客流密度', '单列载客量'];
    const maxValues = [Math.max(...capData), Math.max(...pasData), Math.max(...trainData)];
    const minValues = [Math.min(...capData), Math.min(...pasData), Math.min(...trainData)];
    const heatData = [];
    dataList.forEach((item, i) => {
      const values = [item.capacityDensity, item.passengerDensity, item.avgPassPerTrain];
      indicators.forEach((ind, j) => {
        const norm = maxValues[j] - minValues[j] === 0 ? 5 : (values[j] - minValues[j]) / (maxValues[j] - minValues[j]) * 10;
        heatData.push([j, i, Number(norm.toFixed(1))]);
      });
    });
    const yAxisData = dataList.map(d => d.macroRegion);
    heatmapChart.setOption({
      tooltip: {
        position: 'top',
        formatter: (params) => {
          const indicatorName = indicators[params.value[0]];
          const regionName = yAxisData[params.value[1]];
          const rawValue = [capData[params.value[1]], pasData[params.value[1]], trainData[params.value[1]]][params.value[0]];
          return `${regionName} - ${indicatorName}<br/>标准评分：${params.value[2]} / 10<br/>原始值：${fmtNum(rawValue,4)}`;
        }
      },
      grid: { left: 80, right: 50, top: 10, bottom: 65 },
      xAxis: {
        type: 'category',
        data: indicators,
        splitArea: { show: true },
        axisLabel: { margin: 8, fontSize: 11, color: 'rgba(255,255,255,0.4)' }
      },
      yAxis: { type: 'category', data: yAxisData, splitArea: { show: true }, axisLabel: { color: 'rgba(255,255,255,0.4)' } },
      visualMap: {
        min: 0,
        max: 10,
        calculable: true,
        orient: 'horizontal',
        left: 'center',
        bottom: 0,
        textStyle: { color: 'rgba(255,255,255,0.3)', fontSize: 11 },
        inRange: { color: ['#0a1628', '#1a3a6a', '#2a5a8a', '#4a8aba', '#6abaea', '#8ad0fa'] },
        itemWidth: 15,
        itemHeight: 120
      },
      series: [{
        type: 'heatmap',
        data: heatData,
        label: { show: true, fontSize: 10, formatter: (p) => p.value[2], color: 'rgba(255,255,255,0.8)' }
      }]
    });
  }
};

// ==================== 响应式处理 ====================
const handleResize = () => {
  allCharts().forEach(chart => chart.resize());
};

// ==================== 数据加载 ====================
const fetchData = async () => {
  try {
    const res = await axios.get(`${API_BASE}/sdma/region_index`);
    const dataList = res.data.data;
    if (!dataList || dataList.length === 0) return;

    updateRanking(dataList);
    initCharts(dataList);
  } catch (err) {
    console.error('数据加载失败：', err);
  }
};

// ==================== 生命周期 ====================
onMounted(() => {
  fetchData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  allCharts().forEach(chart => chart.dispose());
});
</script>

<style scoped>
/* ==================== 全局变量与基础样式 ==================== */
.dashboard-sdma {
  --bg: #0a0e1a;
  --text-primary: #e2e8f0;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --card-bg: rgba(255,255,255,0.04);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.3);
  --shadow-md: 0 4px 16px rgba(0,0,0,0.4);
  --shadow-lg: 0 8px 30px rgba(0,0,0,0.5);
  --radius: 14px;
  --radius-lg: 20px;
  padding: 28px 32px 40px;
  max-width: 1600px;
  margin: 0 auto;
  background: var(--bg);
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: var(--text-primary);
  position: relative;
  overflow: hidden;
  min-height: 100vh;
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
  background: rgba(64, 158, 255, 0.2);
  border-radius: 50%;
  animation: floatParticle linear infinite;
  box-shadow: 0 0 10px rgba(64, 158, 255, 0.05);
}
@keyframes floatParticle {
  0% { transform: translateY(0) translateX(0) scale(1); opacity: 0.2; }
  25% { transform: translateY(-30vh) translateX(20px) scale(1.2); opacity: 0.5; }
  50% { transform: translateY(-60vh) translateX(-20px) scale(0.8); opacity: 0.2; }
  75% { transform: translateY(-80vh) translateX(30px) scale(1.1); opacity: 0.4; }
  100% { transform: translateY(-100vh) translateX(-10px) scale(1); opacity: 0; }
}

/* 头部 */
.header { text-align: center; margin-bottom: 28px; position: relative; z-index: 1; }
.badge { display: inline-block; background: linear-gradient(135deg, #5b7fff, #7c5cfc); color: #fff; font-size: 12px; font-weight: 600; letter-spacing: 2px; padding: 6px 18px; border-radius: 20px; margin-bottom: 14px; }
h1 { font-size: 30px; font-weight: 700; background: linear-gradient(135deg, #60a5fa, #a78bfa, #60a5fa); background-size: 200% 200%; -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: shimmer 3s ease-in-out infinite; margin-bottom: 10px; line-height: 1.4; }
@keyframes shimmer { 0%, 100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }
.subtitle { color: var(--text-muted); font-size: 14px; }

/* ===== 公式展示栏 ===== */
.formula-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 10px 18px;
  background: rgba(255,255,255,0.03);
  border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.05);
  margin-bottom: 16px;
  z-index: 1;
  flex-wrap: wrap;
  justify-content: center;
}
.formula-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
.formula-label {
  font-size: 12px;
  font-weight: 600;
  color: #60a5fa;
  white-space: nowrap;
}
.formula-expr {
  font-size: 12px;
  color: rgba(255,255,255,0.5);
  font-family: 'Courier New', monospace;
  background: rgba(255,255,255,0.04);
  padding: 2px 8px;
  border-radius: 4px;
}
.formula-unit {
  font-size: 11px;
  color: rgba(255,255,255,0.3);
}
.formula-divider {
  width: 1px;
  height: 24px;
  background: rgba(255,255,255,0.06);
}

/* 图表网格 - 3列 */
.charts-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 24px; position: relative; z-index: 1; }
.chart-panel { background: var(--card-bg); border-radius: var(--radius-lg); padding: 18px 16px 12px; box-shadow: var(--shadow-md); display: flex; flex-direction: column; border: 1px solid rgba(255,255,255,0.04); backdrop-filter: blur(20px); }
.chart-panel-full { grid-column: span 3; }
.chart-title { font-size: 14px; font-weight: 600; margin-bottom: 6px; display: flex; align-items: center; gap: 8px; color: rgba(255,255,255,0.8); }
.dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.chart-container { width: 100%; height: 280px; min-height: 280px; }

/* 底部面板 */
.bottom-panel { background: var(--card-bg); border-radius: var(--radius-lg); padding: 20px 24px 16px; box-shadow: var(--shadow-md); border: 1px solid rgba(255,255,255,0.04); backdrop-filter: blur(20px); position: relative; z-index: 1; }
.panel-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.panel-title { font-size: 15px; font-weight: 700; color: rgba(255,255,255,0.9); }
.panel-badge { font-size: 11px; padding: 4px 12px; border-radius: 12px; background: rgba(255,255,255,0.06); color: var(--text-muted); }
.table-wrapper { overflow-x: auto; }
.rank-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.rank-table th { text-align: left; padding: 8px 12px; font-weight: 600; color: var(--text-muted); font-size: 10px; letter-spacing: 0.5px; text-transform: uppercase; border-bottom: 1px solid rgba(255,255,255,0.06); }
.rank-table td { padding: 8px 12px; border-bottom: 1px solid rgba(255,255,255,0.03); color: rgba(255,255,255,0.7); }
.rank-table tbody tr:hover td { background: rgba(255,255,255,0.03); }
.rank-table td strong { color: rgba(255,255,255,0.9); }

.rank-badge {
  display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px; border-radius: 50%; font-weight: 700; font-size: 12px;
}
.rank-1 { background: rgba(245, 158, 11, 0.25); color: #f59e0b; }
.rank-2 { background: rgba(148, 163, 184, 0.2); color: #94a3b8; }
.rank-3 { background: rgba(180, 83, 9, 0.2); color: #b45309; }
.rank-other { background: rgba(255,255,255,0.04); color: rgba(255,255,255,0.3); }

.match-tag { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 11px; font-weight: 500; }
.match-good { background: rgba(52, 211, 153, 0.15); color: #34d399; }
.match-warn { background: rgba(251, 191, 36, 0.15); color: #fbbf24; }
.match-over { background: rgba(251, 113, 133, 0.15); color: #fb7185; }

/* ===== 响应式 ===== */
@media (max-width: 1400px) {
  .charts-grid { grid-template-columns: 1fr 1fr; }
  .chart-panel-full { grid-column: span 2; }
}
@media (max-width: 768px) {
  .dashboard-sdma { padding: 16px 12px 24px; }
  .charts-grid { grid-template-columns: 1fr; }
  .chart-panel-full { grid-column: span 1; }
  h1 { font-size: 22px; }
  .chart-container { height: 260px; min-height: 260px; }
  .formula-bar { gap: 8px; padding: 8px 12px; }
  .formula-item { flex-wrap: wrap; }
  .formula-divider { display: none; }
}
</style>