<template>
  <div class="home">
    <!-- 动态背景粒子 -->
    <div class="bg-particles">
      <div v-for="i in 12" :key="i" class="particle" :style="getParticleStyle(i)"></div>
    </div>

    <h2>🚄 全国高铁区域运力与客流差异大数据分析系统</h2>
    <p class="desc">系统提供客流量趋势分析、线路对比、区域分布等功能</p>

    <div v-if="loading" class="loading">加载数据中...</div>

    <div v-else>
      <div class="quick-cards">
        <div class="card" v-for="item in quickStats" :key="item.label">
          <div class="card-icon">{{ item.icon }}</div>
          <div class="card-value">{{ item.value }}</div>
          <div class="card-label">{{ item.label }}</div>
          <div class="card-change">{{ item.change }}</div>
        </div>
      </div>

      <!-- ===== 数据覆盖标签墙 ===== -->
      <div class="tags-section">
        <div class="tags-header">
          <span class="tags-icon">🏷️</span>
          <span class="tags-title">数据覆盖</span>
          <span class="tags-count">{{ allTags.length }} 个维度</span>
        </div>
        <div class="tags-cloud">
          <span 
            v-for="tag in allTags" 
            :key="tag"
            class="tag-item"
            :style="{ 
              fontSize: tagSize(tag),
              color: tagColor(tag),
              animationDelay: (Math.random() * 0.5) + 's'
            }"
          >
            #{{ tag }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API_BASE = 'http://localhost:5000/api'

const loading = ref(true)
const quickStats = ref([
  { icon: '👥', value: '--', label: '总客流量', change: '全国合计' },
  { icon: '🚄', value: '--', label: '总运力', change: '总车次' },
  { icon: '💰', value: '--', label: '总投资', change: '全国累计' },
])

const allTags = [
  '高铁线路', '区域分析', '运力匹配', '客流预测', '配套设施',
  '运营效能', '枢纽车站', '换乘分析', '投资效率', '客货比',
  '站点等级', '年度趋势', '城市排名', '速度分布', '客流负荷'
]

const getParticleStyle = (i) => {
  return {
    left: Math.random() * 100 + '%',
    top: Math.random() * 100 + '%',
    width: (2 + Math.random() * 4) + 'px',
    height: (2 + Math.random() * 4) + 'px',
    animationDuration: (15 + Math.random() * 25) + 's',
    animationDelay: (Math.random() * 20) + 's'
  }
}

const tagSize = (tag) => {
  const sizes = ['14px', '16px', '18px', '20px', '22px']
  return sizes[Math.floor(Math.random() * sizes.length)]
}

const tagColor = (tag) => {
  const colors = [
    '#60a5fa', '#34d399', '#fbbf24', '#f472b6', '#a78bfa',
    '#fb923c', '#22d3ee', '#f87171', '#4ade80', '#c084fc'
  ]
  return colors[Math.floor(Math.random() * colors.length)]
}

// 千分位格式化
const formatNumber = (num) => {
  if (num === undefined || num === null) return '--'
  return Number(num).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await axios.get(`${API_BASE}/home`, {
      params: { year: 2023 }
    })
    const d = res.data

    quickStats.value = [
      { 
        icon: '👥', 
        value: d.total_passenger ? formatNumber(d.total_passenger) + ' 人次' : '--', 
        label: '总客流量', 
        change: '全国合计' 
      },
      { 
        icon: '🚄', 
        value: d.total_capacity ? formatNumber(d.total_capacity) + ' 对' : '--', 
        label: '总运力', 
        change: '日均车次' 
      },
      { 
        icon: '💰', 
        value: d.total_invest ? formatNumber(d.total_invest) + ' 元' : '--', 
        label: '总投资', 
        change: '全国累计' 
      },
    ]
    loading.value = false
  } catch (error) {
    console.error('数据加载失败:', error)
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.home {
  background: #0a0e1a;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  min-height: 500px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background-image:
    radial-gradient(ellipse at 20% 50%, rgba(79, 195, 247, 0.05) 0%, transparent 60%),
    radial-gradient(ellipse at 80% 20%, rgba(167, 139, 250, 0.04) 0%, transparent 50%);
}

/* ===== 动态背景粒子 ===== */
.bg-particles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.particle {
  position: absolute;
  background: rgba(64, 158, 255, 0.15);
  border-radius: 50%;
  animation: floatParticle linear infinite;
  box-shadow: 0 0 10px rgba(64, 158, 255, 0.05);
}
@keyframes floatParticle {
  0% { transform: translateY(0) translateX(0) scale(1); opacity: 0.3; }
  25% { transform: translateY(-30vh) translateX(20px) scale(1.2); opacity: 0.6; }
  50% { transform: translateY(-60vh) translateX(-20px) scale(0.8); opacity: 0.3; }
  75% { transform: translateY(-80vh) translateX(30px) scale(1.1); opacity: 0.5; }
  100% { transform: translateY(-100vh) translateX(-10px) scale(1); opacity: 0; }
}

.home h2 {
  font-size: 28px;
  color: #fff;
  margin-bottom: 12px;
  position: relative;
  z-index: 1;
}
.home .desc {
  color: rgba(255,255,255,0.5);
  font-size: 15px;
  margin-bottom: 40px;
  position: relative;
  z-index: 1;
}
.loading {
  padding: 60px;
  color: rgba(255,255,255,0.4);
  font-size: 16px;
  position: relative;
  z-index: 1;
}

.quick-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-bottom: 40px;
  max-width: 900px;
  margin-left: auto;
  margin-right: auto;
  position: relative;
  z-index: 1;
}

.card {
  background: rgba(255,255,255,0.04);
  border-radius: 16px;
  padding: 32px 24px;
  border: 1px solid rgba(255,255,255,0.06);
  backdrop-filter: blur(20px);
  transition: all 0.3s ease;
}
.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(64, 158, 255, 0.1);
  border-color: rgba(64, 158, 255, 0.3);
}

.card-icon {
  font-size: 36px;
  margin-bottom: 8px;
}
.card-value {
  font-size: 28px;
  font-weight: 700;
  color: #fff;
  word-break: break-all;
}
.card-label {
  font-size: 14px;
  color: rgba(255,255,255,0.4);
  margin-top: 4px;
}
.card-change {
  font-size: 12px;
  color: rgba(255,255,255,0.25);
  margin-top: 8px;
  padding: 2px 12px;
  display: inline-block;
  border-radius: 12px;
  background: rgba(255,255,255,0.04);
}

/* ===== 数据覆盖标签墙 ===== */
.tags-section {
  max-width: 900px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
  background: rgba(255,255,255,0.03);
  border-radius: 16px;
  padding: 24px 30px 30px;
  border: 1px solid rgba(255,255,255,0.05);
  backdrop-filter: blur(10px);
}

.tags-header {
  display: flex;
align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 18px;
}

.tags-icon {
  font-size: 20px;
}

.tags-title {
  font-size: 16px;
  font-weight: 600;
  color: rgba(255,255,255,0.7);
  letter-spacing: 1px;
}

.tags-count {
  font-size: 12px;
  color: rgba(255,255,255,0.25);
  background: rgba(255,255,255,0.05);
  padding: 2px 12px;
  border-radius: 20px;
}

.tags-cloud {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px 18px;
}

.tag-item {
  display: inline-block;
  font-weight: 500;
  opacity: 0.8;
  transition: all 0.3s ease;
  cursor: default;
  padding: 2px 4px;
  border-radius: 4px;
  animation: tagFadeIn 0.6s ease-out both;
}

.tag-item:hover {
  opacity: 1;
  transform: scale(1.08);
  text-shadow: 0 0 20px rgba(64, 158, 255, 0.3);
}

@keyframes tagFadeIn {
  0% { opacity: 0; transform: scale(0.8); }
  100% { opacity: 0.8; transform: scale(1); }
}

.quick-links {
  display: flex;
  justify-content: center;
  gap: 20px;
  position: relative;
  z-index: 1;
}
.link-btn {
  display: inline-block;
  padding: 12px 32px;
  background: #409EFF;
  color: #fff;
  border-radius: 8px;
  text-decoration: none;
  font-size: 15px;
  transition: background 0.2s;
}
.link-btn:hover {
  background: #66b1ff;
}

@media (max-width: 768px) {
  .quick-cards {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  .home h2 {
    font-size: 20px;
  }
  .quick-links {
    flex-direction: column;
    align-items: center;
  }
  .tags-section {
    padding: 18px 16px 22px;
  }
  .tags-cloud {
    gap: 8px 14px;
  }
  .tag-item {
    font-size: 13px !important;
  }
  .tags-header {
    flex-wrap: wrap;
  }
}
</style>