<template>
  <div ref="chartRef" style="width:100%;height:100%"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] },
  height: { type: String, default: '260px' }
})

const chartRef = ref(null)
let chart = null

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value, 'dark')
  
  const years = ['2020', '2021', '2022', '2023']
  const regions = ['华东', '华南', '华中', '华北', '西南', '西北']
  
  const option = {
    tooltip: {
      position: 'top',
      formatter: function(params) {
        return `<strong>${regions[params.value[1]]}</strong> ${years[params.value[0]]}年<br/>运力: ${params.value[2].toLocaleString()} 对`
      }
    },
    grid: {
      top: 20,
      bottom: 40,
      left: 60,
      right: 20
    },
    xAxis: {
      type: 'category',
      data: years,
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } },
      axisLabel: { color: 'rgba(255,255,255,0.5)' },
      splitArea: { show: true, areaStyle: { color: 'rgba(255,255,255,0.02)' } }
    },
    yAxis: {
      type: 'category',
      data: regions,
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } },
      axisLabel: { color: 'rgba(255,255,255,0.5)' },
      splitArea: { show: true, areaStyle: { color: 'rgba(255,255,255,0.02)' } }
    },
    visualMap: {
      min: 0,
      max: 1000000,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      textStyle: { color: 'rgba(255,255,255,0.3)' },
      inRange: {
        color: ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027']
      }
    },
    series: [{
      type: 'heatmap',
      data: props.data,
      label: {
        show: true,
        formatter: function(params) {
          return (params.value[2] / 10000).toFixed(0) + '万'
        },
        color: 'rgba(255,255,255,0.8)',
        fontSize: 10
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowColor: 'rgba(0,0,0,0.5)'
        }
      }
    }]
  }
  
  chart.setOption(option)
  chart.resize()
}

const resize = () => {
  chart?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resize)
})

watch(() => props.data, () => {
  if (chart) {
    chart.setOption({ series: [{ data: props.data }] })
  }
}, { deep: true })

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})
</script>