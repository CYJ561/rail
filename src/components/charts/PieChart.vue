<template>
  <div ref="chartRef" class="chart"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, required: true },
  height: { type: String, default: '300px' },
  nameKey: { type: String, default: 'name' },
  valueKey: { type: String, default: 'value' }
})

const chartRef = ref(null)
let chart = null
const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399', '#9B59B6', '#1ABC9C']

const initChart = () => {
  if (!chartRef.value || !props.data.length) return
  
  if (chart) {
    chart.dispose()
    chart = null
  }
  
  chart = echarts.init(chartRef.value)

  chart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: function(params) {
        return `<strong>${params.name}</strong><br/>${params.value.toFixed(0)}<br/>占比: ${params.percent}%`
      }
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
      textStyle: { color: '#5a6a7e', fontSize: 12 }
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['45%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 6,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        formatter: '{d}%',
        fontSize: 11,
        color: '#5a6a7e'
      },
      labelLine: {
        length: 10,
        length2: 14,
        lineStyle: { color: '#dcdfe6' }
      },
      data: props.data.map((d, i) => ({
        name: d[props.nameKey],
        value: d[props.valueKey],
        itemStyle: { color: colors[i % colors.length] }
      }))
    }]
  })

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