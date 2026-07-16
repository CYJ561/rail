<template>
  <div ref="chartRef" class="chart"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, required: true },
  height: { type: String, default: '300px' },
  xKey: { type: String, required: true },
  yKey: { type: String, required: true },
  label: { type: String, default: '' },
  scatter: { type: Boolean, default: false }
})

const chartRef = ref(null)
let chart = null

const initChart = () => {
  if (!chartRef.value || !props.data.length) return
  
  if (chart) {
    chart.dispose()
    chart = null
  }
  
  chart = echarts.init(chartRef.value)

  const option = {
    tooltip: {
      trigger: props.scatter ? 'item' : 'axis',
      formatter: props.scatter ? function(params) {
        return `${params.data[0]}<br/>客流量: ${params.data[1].toFixed(0)}`
      } : undefined
    },
    grid: {
      left: 60,
      right: 30,
      bottom: props.scatter ? 40 : 30,
      top: 20
    },
    xAxis: {
      type: props.scatter ? 'value' : 'category',
      name: props.scatter ? '日均车次' : '',
      nameTextStyle: { color: '#8a9aa8', fontSize: 11 },
      axisLabel: { color: '#8a9aa8', fontSize: 11 },
      splitLine: props.scatter ? { lineStyle: { color: '#f0f2f5', type: 'dashed' } } : { show: false }
    },
    yAxis: {
      type: 'value',
      name: props.label || '客流量',
      nameTextStyle: { color: '#8a9aa8', fontSize: 11 },
      axisLabel: { color: '#8a9aa8', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f0f2f5', type: 'dashed' } }
    },
    series: [{
      type: props.scatter ? 'scatter' : 'line',
      data: props.scatter ? props.data.map(d => [d[props.xKey], d[props.yKey]]) : props.data.map(d => d[props.yKey]),
      smooth: !props.scatter,
      symbolSize: props.scatter ? 12 : 6,
      lineStyle: { color: '#409EFF', width: 2 },
      itemStyle: { color: '#409EFF' }
    }]
  }

  chart.setOption(option)
  chart.resize()
}

onMounted(() => {
  nextTick(() => {
    initChart()
  })
})

watch(() => props.data, () => {
  nextTick(() => {
    initChart()
  })
}, { deep: true })

window.addEventListener('resize', () => {
  if (chart) {
    chart.resize()
  }
})
</script>

<style scoped>
.chart {
  width: 100%;
  height: v-bind(height);
}
</style>