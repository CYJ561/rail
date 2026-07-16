<template>
  <header class="header">
    <div class="logo">
      <span class="icon">🚄</span>
      <span class="title">全国高铁区域运力与客流差异大数据分析系统</span>
    </div>
    <div class="header-right">
      <span class="time">{{ now }}</span>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const now = ref('')
let timer = null

const updateTime = () => {
  const d = new Date()
  now.value = d.toLocaleString('zh-CN')
}

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
})
onUnmounted(() => {
  clearInterval(timer)
})
</script>

<style scoped>
.header {
  height: 60px;
  background: linear-gradient(135deg, #1a1a2e, #16213e);
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  flex-shrink: 0;
  border-bottom: 2px solid #667eea;
}
.logo {
  display: flex;
  align-items: center;
  gap: 12px;
}
.logo .icon {
  font-size: 28px;
}
.logo .title {
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 2px;
}
.header-right {
  font-size: 14px;
  color: rgba(255,255,255,0.6);
}
</style>