<template>
  <div class="stat-card">
    <div class="stat-value">{{ data.value }}</div>
    <div class="stat-label">{{ data.label }}</div>
    <span v-if="data.change" class="stat-change" :class="{ up: data.up, down: !data.up, neutral: data.up === null }">
      {{ data.change }}
    </span>
  </div>
</template>

<script setup>
defineProps(['data'])
</script>

<style scoped>
.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
}
.stat-label {
  font-size: 13px;
  color: #8a9aa8;
  margin: 4px 0 8px;
}
.stat-change {
  font-size: 12px;
  padding: 2px 12px;
  border-radius: 12px;
}
.stat-change.up {
  color: #67C23A;
  background: #f0f9eb;
}
.stat-change.down {
  color: #F56C6C;
  background: #fef0f0;
}
.stat-change.neutral {
  color: #909399;
  background: #f4f4f5;
}
</style>