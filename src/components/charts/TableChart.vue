<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, i) in data" :key="i">
          <td v-for="col in columns" :key="col.key">
            {{ row[col.key] }}
          </td>
        </tr>
      </tbody>
    </table>
    <div v-if="!data.length" class="empty">暂无数据</div>
  </div>
</template>

<script setup>
defineProps({
  data: { type: Array, required: true },
  columns: { type: Array, required: true }
})
</script>

<style scoped>
.table-wrap {
  width: 100%;
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
th {
  background: #f5f7fa;
  color: #5a6a7e;
  font-weight: 600;
  padding: 10px 12px;
  text-align: left;
  border-bottom: 2px solid #e8ecf1;
}
td {
  padding: 8px 12px;
  border-bottom: 1px solid #f0f2f5;
  color: #333;
}
tr:hover td {
  background: #f8f9fc;
}
.empty {
  padding: 30px;
  text-align: center;
  color: #c0c4cc;
}
</style>