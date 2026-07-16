<!-- components/charts/PolarBarChart.vue -->
<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] },
  height: { type: String, default: '280px' }
})

const chartRef = ref(null)
let chart = null

const getOption = () => {
  const years = props.data.map(d => d.year + '年')
  const values = props.data.map(d => d.value)

  return {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 13 },
      formatter: function(params) {
        return `<strong>${params.name}</strong><br/>运力: ${params.value.toLocaleString()} 对`
      }
    },
    // 1. 极坐标基础设置（您想缩多小就调半径即可）
    polar: {
      radius: ['25%', '75%'], // 您觉得这里大就改小外圈，比如 ['25%', '70%']
      center: ['50%', '60%'] // 偏下一点，给年份留位置
    },
    // 2. 角度轴（显示年份）
    angleAxis: {
      type: 'category',
      data: years,
      startAngle: 90, // 必写：强制从 12点方向开始，绝对不乱
      axisLine: { show: false },
      axisLabel: { 
        color: 'rgba(255,255,255,0.75)', 
        fontSize: 14, 
        fontWeight: 'bold',
        margin: 15 // 年份文字和外圈的距离
      },
      splitLine: { show: false }
    },
    // 3. 半径轴（隐藏刻度，保留极淡网格线）
    radiusAxis: {
      show: false,
      splitLine: { 
        show: true,
        lineStyle: { color: 'rgba(255,255,255,0.03)' } 
      }
    },
    // 4. 核心数据系列（【关键】使用官网的堆叠 stack 写法制图）
    series: [
      // A层：底部透明填充层，用来把柱子基础高度垫起来
      {
        type: 'bar',
        name: '基础层',
        coordinateSystem: 'polar',
        stack: 'total',
        silent: true, // 不响应鼠标事件
        barWidth: '60%', // 控制柱子宽度
        itemStyle: { color: 'transparent' },
        data: values.map(() => 0) // 所有柱子从 0 开始
      },
      // B层：实际展示的渐变柱子（官网常规做法）
      {
        type: 'bar',
        name: '运力',
        coordinateSystem: 'polar',
        stack: 'total',
        barWidth: '60%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#60a5fa' },
            { offset: 1, color: 'rgba(96, 165, 250, 0.2)' }
          ]),
          borderRadius: [10, 10, 0, 0] // 只有顶部有圆角，保证不互相挤压
        },
        data: values
      }
    ]
  }
}

const initChart = () => {
  if (!chartRef.value) return
  if (chart) chart.dispose()
  chart = echarts.init(chartRef.value, 'dark')
  chart.setOption(getOption())
  chart.resize()
}

const resize = () => {
  chart?.resize()
}

const updateChart = () => {
  if (chart) {
    chart.setOption(getOption(), true)
  }
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resize)
})

watch(() => props.data, () => {
  updateChart()
}, { deep: true })

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
  overflow: hidden; 
}
</style>