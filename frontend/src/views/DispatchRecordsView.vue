<template>
  <div class="page">
    <div class="page-header">
      <h2>调度记录</h2>
      <p class="desc">审计每一次调度操作，追踪订单分配与状态变更。</p>
    </div>
    <el-card class="card">
      <el-table :data="records" v-loading="loading" border>
        <el-table-column label="订单号" width="140">
          <template #default="{ row }">{{ row.order?.order_no }}</template>
        </el-table-column>
        <el-table-column label="车辆">
          <template #default="{ row }">{{ row.vehicle?.plate_no }}</template>
        </el-table-column>
        <el-table-column prop="action" label="操作" width="100" />
        <el-table-column prop="detail" label="详情" />
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getDispatchRecords } from '../api/dispatch'

const records = ref<unknown[]>([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const res = await getDispatchRecords()
    records.value = res.data?.results ?? res.data ?? []
  } catch {
    records.value = []
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header h2 {
  font-size: 20px;
  margin-bottom: 4px;
}

.page-header .desc {
  font-size: 13px;
  color: #6b7280;
}

.card {
  border-radius: 14px;
}
</style>
