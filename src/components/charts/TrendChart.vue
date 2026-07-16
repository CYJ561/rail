<template>
  <div ref="chartRef" class="chart"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, required: true },
  height: { type: String, default: '300px' },
  xKey: { type: String, default: 'year' },
  yKey: { type: String, default: 'value' },
  label: { type: String, default: '客流量' }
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

  const history = props.data.filter(d => d.type === '历史' || d.type === '历史数据')
  const forecast = props.data.filter(d => d.type === '预测' || d.type === '预测数据')

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        let html = `<strong>${params[0].axisValue}</strong><br/>`
        params.forEach(p => {
          html += `${p.marker} ${p.seriesName}: ${p.value.toFixed(0)}<br/>`
        })
        return html
      }
    },
    // 图例隐藏
    legend: { show: false },
    grid: {
      left: 60,
      right: 30,
      bottom: 30,
      top: 20
    },
    xAxis: {
      type: 'category',
      data: props.data.map(d => d[props.xKey]),
      axisLabel: { color: '#8a9aa8', fontSize: 11 }
    },
    yAxis: {
      type: 'value',
      name: props.label,
      nameTextStyle: { color: '#8a9aa8', fontSize: 11 },
      axisLabel: { color: '#8a9aa8', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f0f2f5', type: 'dashed' } }
    },
    series: [
      {
        name: '历史数据',
        type: 'line',
        data: history.map(d => d[props.yKey]),
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: '#409EFF', width: 3 },
        itemStyle: { color: '#409EFF' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(64,158,255,0.3)' },
              { offset: 1, color: 'rgba(64,158,255,0.02)' }
            ]
          }
        }
      }
    ]
  }

  // 如果有预测数据才加预测系列
  if (forecast.length) {
    option.series.push({
      name: '预测数据',
      type: 'line',
      data: forecast.map(d => d[props.yKey]),
      smooth: true,
      symbol: 'diamond',
      symbolSize: 12,
      lineStyle: { color: '#F56C6C', width: 3, type: 'dashed' },
      itemStyle: { color: '#F56C6C' }
    })
  }

  chart.setOption(option)
  chart.resize()
}

onMounted(() => {
  nextTick(() => { initChart() })
})

watch(() => props.data, () => {
  nextTick(() => { initChart() })
}, { deep: true })

window.addEventListener('resize', () => {
  if (chart) chart.resize()
})
</script>

<style scoped>
.chart {
  width: 100%;
  height: v-bind(height);
}
</style>