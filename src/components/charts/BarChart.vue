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
  horizontal: { type: Boolean, default: false }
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
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params) {
        const p = params[0]
        return `<strong>${p.name}</strong><br/>${p.value.toFixed(0)}`
      }
    },
    grid: {
      left: props.horizontal ? 100 : 50,
      right: 40,
      bottom: props.horizontal ? 20 : 50,
      top: 20
    },
    xAxis: props.horizontal ? {
      type: 'value',
      name: props.label,
      nameTextStyle: { color: '#8a9aa8', fontSize: 11 },
      axisLabel: { color: '#8a9aa8', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f0f2f5', type: 'dashed' } }
    } : {
      type: 'category',
      data: props.data.map(d => d[props.xKey]),
      axisLabel: { 
        color: '#8a9aa8', 
        fontSize: 11,
        rotate: props.data.length > 8 ? 30 : 0
      }
    },
    yAxis: props.horizontal ? {
      type: 'category',
      data: props.data.map(d => d[props.xKey]),
      axisLabel: { color: '#8a9aa8', fontSize: 11 }
    } : {
      type: 'value',
      name: props.label,
      nameTextStyle: { color: '#8a9aa8', fontSize: 11 },
      axisLabel: { color: '#8a9aa8', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f0f2f5', type: 'dashed' } }
    },
    series: [{
      type: 'bar',
      data: props.data.map(d => ({
        value: d[props.yKey],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(
            props.horizontal ? 0 : 0,
            0,
            props.horizontal ? 1 : 0,
            props.horizontal ? 0 : 1,
            [{ offset: 0, color: '#409EFF' }, { offset: 1, color: '#67C23A' }]
          ),
          borderRadius: props.horizontal ? [0, 4, 4, 0] : [4, 4, 0, 0]
        }
      })),
      barWidth: '50%',
      label: {
        show: true,
        position: props.horizontal ? 'right' : 'top',
        formatter: (p) => p.value.toFixed(0),
        fontSize: 10,
        color: '#8a9aa8'
      }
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