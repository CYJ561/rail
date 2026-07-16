<!-- src/components/charts/RadarChart.vue -->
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

// 维度配置
const dimensions = [
  { name: '运力规模', max: 100 },
  { name: '客运强度', max: 100 },
  { name: '路网密度', max: 100 },
  { name: '投资效率', max: 100 },
  { name: '枢纽化水平', max: 100 }
]

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value, 'dark')
  
  const option = {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,14,26,0.9)',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: function(params) {
        let html = `<strong>${params.name}</strong><br/>`
        params.value.forEach((v, i) => {
          html += `${dimensions[i].name}: ${v.toFixed(0)}<br/>`
        })
        return html
      }
    },
    legend: {
      data: props.data.map(d => d.name),
      textStyle: { color: 'rgba(255,255,255,0.6)', fontSize: 11 },
      bottom: 0,
      itemWidth: 12,
      itemHeight: 8
    },
    radar: {
      indicator: dimensions.map(d => ({
        name: d.name,
        max: d.max
      })),
      radius: '65%',
      center: ['50%', '48%'],
      axisName: {
        color: 'rgba(255,255,255,0.6)',
        fontSize: 11,
        fontWeight: 500
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(64,158,255,0.02)', 'rgba(64,158,255,0.05)']
        }
      },
      axisLine: {
        lineStyle: { color: 'rgba(255,255,255,0.08)' }
      },
      splitLine: {
        lineStyle: { color: 'rgba(255,255,255,0.06)' }
      }
    },
    series: [{
      type: 'radar',
      data: props.data.map((d, i) => ({
        value: d.values,
        name: d.name,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: d.color + '66' },
            { offset: 1, color: d.color + '11' }
          ])
        },
        lineStyle: {
          color: d.color,
          width: 2
        },
        itemStyle: {
          color: d.color
        }
      })),
      symbol: 'circle',
      symbolSize: 5,
      emphasis: {
        lineStyle: { width: 3 }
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
    chart.setOption({
      legend: { data: props.data.map(d => d.name) },
      series: [{
        data: props.data.map(d => ({
          value: d.values,
          name: d.name,
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: d.color + '66' },
              { offset: 1, color: d.color + '11' }
            ])
          },
          lineStyle: { color: d.color },
          itemStyle: { color: d.color }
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