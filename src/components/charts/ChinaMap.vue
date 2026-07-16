<template>
  <div ref="chartRef" class="chart"></div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const props = defineProps({
  height: { type: String, default: '450px' },
  year: { type: Number, default: 2023 }
})

const chartRef = ref(null)
let chart = null
const API_BASE = 'http://localhost:5000/api'

const initChart = async () => {
  if (!chartRef.value) return

  try {
    // 加载中国地图
    const mapRes = await axios.get('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json')
    const chinaMap = mapRes.data
    echarts.registerMap('china', chinaMap)

    // 获取线路数据
    const lineRes = await axios.get(`${API_BASE}/line/map`, {
      params: { year: props.year }
    })
    const data = lineRes.data

    if (chart) {
      chart.dispose()
      chart = null
    }

    chart = echarts.init(chartRef.value)

    const linesData = data.lines.map(line => ({
      name: line.line_name,
      coords: [line.start_coord, line.end_coord],
      speed: line.max_speed,
      passenger: line.total_passenger
    }))

    const cityData = data.cities.map(city => ({
      name: city.name,
      value: city.coord
    }))

    const option = {
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(10, 20, 50, 0.85)',
        borderColor: 'rgba(0, 200, 255, 0.3)',
        borderWidth: 1,
        textStyle: { color: '#c8e6ff', fontSize: 12 },
        formatter: function(params) {
          if (params.seriesType === 'lines') {
            return `<strong style="color:#00d4ff">${params.name}</strong><br/>时速: <span style="color:#ffd700">${params.data.speed}</span> km/h<br/>客流量: <span style="color:#ffd700">${params.data.passenger.toFixed(0)}</span>`
          }
          if (params.seriesType === 'scatter') {
            return `<strong style="color:#00d4ff">${params.name}</strong>`
          }
          return params.name
        }
      },
      geo: {
        map: 'china',
        roam: true,
        zoom: 1.2,
        center: [104, 35],
        label: { show: false },
        itemStyle: {
          areaColor: '#0a1628',
          borderColor: '#1a3a5c',
          borderWidth: 1.5,
          shadowBlur: 20,
          shadowColor: 'rgba(0, 100, 255, 0.1)'
        },
        emphasis: {
          itemStyle: {
            areaColor: '#0f2040'
          }
        }
      },
      series: [
        {
          name: '高铁线路',
          type: 'lines',
          coordinateSystem: 'geo',
          data: linesData.map(line => ({
            name: line.name,
            coords: line.coords,
            speed: line.speed,
            passenger: line.passenger,
            lineStyle: {
              color: line.speed >= 350 ? '#ff4757' : line.speed >= 300 ? '#ffa502' : '#00d4ff',
              width: 2.5,
              curveness: 0.08,
              shadowBlur: 8,
              shadowColor: line.speed >= 350 ? 'rgba(255,71,87,0.3)' : 'rgba(0,212,255,0.2)'
            }
          })),
          lineStyle: { width: 2.5 },
          label: { show: false },
          animationDuration: 2000,
          animationEasing: 'cubicOut'
        },
        {
          name: '线路发光',
          type: 'lines',
          coordinateSystem: 'geo',
          data: linesData.map(line => ({
            coords: line.coords,
            speed: line.speed,
            lineStyle: {
              color: line.speed >= 350 ? '#ff4757' : line.speed >= 300 ? '#ffa502' : '#00d4ff',
              width: 8,
              curveness: 0.08,
              opacity: 0.12
            }
          })),
          lineStyle: { width: 8, opacity: 0.12 },
          zlevel: 1,
          label: { show: false }
        },
        {
          name: '线路流光',
          type: 'lines',
          coordinateSystem: 'geo',
          data: linesData.map(line => ({
            coords: line.coords,
            speed: line.speed,
            lineStyle: {
              color: line.speed >= 350 ? '#ff4757' : line.speed >= 300 ? '#ffa502' : '#00d4ff',
              width: 1,
              curveness: 0.08,
              opacity: 0.6,
              type: 'dotted'
            }
          })),
          lineStyle: { width: 1, opacity: 0.6, type: 'dotted' },
          zlevel: 2,
          label: { show: false },
          effect: {
            show: true,
            period: 4,
            trailLength: 0.3,
            symbol: 'arrow',
            symbolSize: 6
          }
        },
        {
          name: '枢纽城市',
          type: 'scatter',
          coordinateSystem: 'geo',
          data: cityData,
          symbol: 'circle',
          symbolSize: 10,
          itemStyle: {
            color: '#00d4ff',
            borderColor: 'rgba(0, 212, 255, 0.4)',
            borderWidth: 2,
            shadowBlur: 15,
            shadowColor: 'rgba(0, 212, 255, 0.3)'
          },
          label: { show: false },
          emphasis: {
            itemStyle: {
              color: '#00ff88',
              borderColor: '#00ff88',
              borderWidth: 3,
              shadowBlur: 30,
              shadowColor: 'rgba(0, 255, 136, 0.5)'
            }
          }
        },
        {
          name: '核心枢纽',
          type: 'scatter',
          coordinateSystem: 'geo',
          data: ['北京', '上海', '广州', '深圳', '成都', '武汉', '郑州', '西安'].map(name => {
            const found = cityData.find(c => c.name === name)
            return found ? { name: found.name, value: found.value } : null
          }).filter(Boolean),
          symbol: 'diamond',
          symbolSize: 16,
          itemStyle: {
            color: '#ff4757',
            borderColor: 'rgba(255, 71, 87, 0.6)',
            borderWidth: 2,
            shadowBlur: 25,
            shadowColor: 'rgba(255, 71, 87, 0.4)'
          },
          label: { show: false },
          emphasis: {
            itemStyle: {
              color: '#ff6b81',
              borderColor: '#ff6b81',
              borderWidth: 3,
              shadowBlur: 40,
              shadowColor: 'rgba(255, 71, 87, 0.6)'
            }
          }
        },
        {
          name: '光晕',
          type: 'scatter',
          coordinateSystem: 'geo',
          data: ['北京', '上海', '广州', '深圳', '成都', '武汉', '郑州', '西安'].map(name => {
            const found = cityData.find(c => c.name === name)
            return found ? { name: found.name, value: found.value } : null
          }).filter(Boolean),
          symbol: 'circle',
          symbolSize: 35,
          itemStyle: {
            color: 'rgba(255, 71, 87, 0.08)',
            borderColor: 'rgba(255, 71, 87, 0.05)',
            borderWidth: 0
          },
          zlevel: 0,
          label: { show: false }
        }
      ]
    }

    chart.setOption(option)
    chart.resize()

  } catch (error) {
    console.error('加载地图失败:', error)
  }
}

onMounted(() => {
  nextTick(() => { initChart() })
})

watch(() => props.year, () => {
  nextTick(() => { initChart() })
})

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