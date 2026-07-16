<template>
  <div ref="chartRef" style="width:100%;height:100%"></div>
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

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value, 'dark')
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        const p = params[0]
        return `<strong>${p.axisValue}年</strong><br/>运力: ${p.value.toLocaleString()} 对`
      }
    },
    grid: { top: 30, bottom: 50, left: 60, right: 20 },
    xAxis: {
      type: 'category',
      data: props.data.map(d => d.year),
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } },
      axisLabel: { color: 'rgba(255,255,255,0.5)' }
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
      axisLabel: { color: 'rgba(255,255,255,0.5)' }
    },
    dataZoom: [
      {
        type: 'slider',
        start: 0,
        end: 100,
        height: 20,
        bottom: 0,
        borderColor: 'rgba(255,255,255,0.1)',
        fillerColor: 'rgba(64,158,255,0.2)',
        handleStyle: { color: '#409EFF' },
        textStyle: { color: 'rgba(255,255,255,0.3)' }
      }
    ],
    series: [{
      type: 'line',
      data: props.data.map(d => d.value),
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: {
        width: 3,
        color: '#409EFF'
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64,158,255,0.4)' },
          { offset: 1, color: 'rgba(64,158,255,0.02)' }
        ])
      },
      itemStyle: { color: '#409EFF' },
      markLine: {
        data: [{ type: 'average', name: '平均值' }],
        label: { color: 'rgba(255,255,255,0.4)', fontSize: 11 },
        lineStyle: { color: 'rgba(255,255,255,0.2)', type: 'dashed' }
      }
    }]
  }
  
  chart.setOption(option)
  chart.resize()
}

// 响应式
const resize = () => {
  chart?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resize)
})

watch(() => props.data, () => {
  if (chart) {
    chart.setOption({
      xAxis: { data: props.data.map(d => d.year) },
      series: [{ data: props.data.map(d => d.value) }]
    })
  }
}, { deep: true })

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})
</script>