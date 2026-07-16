<!-- components/charts/BarChart3D.vue -->
<template>
  <div ref="chartRef" style="width:100%;height:100%"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] },
  height: { type: String, default: '300px' }
})

const chartRef = ref(null)
let chart = null

// 高级渐变色
const colorPalette = [
  ['#667eea', '#764ba2'],
  ['#f093fb', '#f5576c'],
  ['#4facfe', '#00f2fe'],
  ['#43e97b', '#38f9d7'],
  ['#fa709a', '#fee140'],
  ['#a18cd1', '#fbc2eb']
]

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value, 'dark')
  
  const regions = props.data.map(d => d.region)
  const values = props.data.map(d => Math.round(d.total_invest / 100000000))
  
  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 13 },
      formatter: function(params) {
        const p = params[0]
        return `<strong>${p.name}</strong><br/>总投资: ${p.value.toFixed(1)} 亿元`
      }
    },
    grid: {
      top: 30,
      bottom: 40,
      left: 70,
      right: 30
    },
    xAxis: {
      type: 'category',
      data: regions,
      axisLine: { 
        lineStyle: { color: 'rgba(255,255,255,0.1)' } 
      },
      axisLabel: { 
        color: 'rgba(255,255,255,0.5)', 
        fontSize: 12,
        fontWeight: 500
      },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '亿元',
      nameTextStyle: { 
        color: 'rgba(255,255,255,0.3)', 
        fontSize: 12 
      },
      splitLine: { 
        lineStyle: { 
          color: 'rgba(255,255,255,0.05)',
          type: 'dashed'
        } 
      },
      axisLabel: { 
        color: 'rgba(255,255,255,0.4)',
        fontSize: 11
      }
    },
    series: [{
      type: 'bar',
      data: values.map((v, i) => ({
        value: v,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colorPalette[i % colorPalette.length][0] },
            { offset: 1, color: colorPalette[i % colorPalette.length][1] + '66' }
          ]),
          borderRadius: [8, 8, 0, 0],
          shadowColor: colorPalette[i % colorPalette.length][0] + '44',
          shadowBlur: 10,
          shadowOffsetY: 4
        }
      })),
      barWidth: '45%',
      label: {
        show: true,
        position: 'top',
        formatter: function(params) {
          return params.value + '亿'
        },
        color: 'rgba(255,255,255,0.7)',
        fontSize: 12,
        fontWeight: 600
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 30,
          shadowColor: 'rgba(64,158,255,0.4)',
          shadowOffsetY: 8
        },
        label: {
          fontSize: 14,
          fontWeight: 'bold'
        }
      },
      // 动画效果
      animationDuration: 1200,
      animationEasing: 'elasticOut'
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
  if (chart && props.data.length) {
    const regions = props.data.map(d => d.region)
    const values = props.data.map(d => Math.round(d.total_invest / 100000000))
    
    chart.setOption({
      xAxis: { data: regions },
      series: [{
        data: values.map((v, i) => ({
          value: v,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: colorPalette[i % colorPalette.length][0] },
              { offset: 1, color: colorPalette[i % colorPalette.length][1] + '66' }
            ]),
            borderRadius: [8, 8, 0, 0],
            shadowColor: colorPalette[i % colorPalette.length][0] + '44',
            shadowBlur: 10,
            shadowOffsetY: 4
          }
        }))
      }]
    })
  }
}, { deep: true })

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})
</script>

<style scoped>
div {
  width: 100%;
  height: 100%;
}
</style>