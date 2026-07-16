<template>
  <aside class="sidebar">
    <nav>
      <router-link to="/" class="menu-item">
        <span class="icon">🏠</span> 首页
      </router-link>
      <router-link to="/overview" class="menu-item">
        <span class="icon">📊</span> 总览
      </router-link>
      <router-link to="/efficiency" class="menu-item">
        <span class="icon">⚡</span> 运营效能分析
      </router-link>
      <router-link to="/lines" class="menu-item">
        <span class="icon">🚉</span> 运力与客流匹配分析
      </router-link>
      <router-link to="/regions" class="menu-item">
        <span class="icon">🌍</span> 区域分析
      </router-link>
      <router-link to="/forecast" class="menu-item">
        <span class="icon">🔮</span> 配套设施适配分析模块
      </router-link>
    </nav>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 200px;
  min-height: calc(100vh - 60px);
  background: #fff;
  border-right: 1px solid #e8ecf1;
  padding: 20px 0;
  flex-shrink: 0;
}
.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 24px;
  color: #5a6a7e;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s;
  border-left: 3px solid transparent;
}
.menu-item:hover {
  background: #f5f7fa;
  color: #409EFF;
}
.menu-item .icon {
  font-size: 18px;
}
.router-link-active {
  background: #ecf5ff;
  color: #409EFF;
  border-left-color: #409EFF;
}
</style>