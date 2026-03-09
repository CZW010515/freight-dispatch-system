<template>
  <div class="page">
    <div class="page-header">
      <h2>实时位置</h2>
      <p class="desc">查看各车辆最新上报位置，辅助调度监控。</p>
    </div>
    <el-card class="card">
      <el-button @click="load" style="margin-bottom: 16px">刷新</el-button>
      <el-table :data="locations" v-loading="loading" border>
        <el-table-column label="车辆" width="120">
          <template #default="{ row }">{{ row.vehicle?.plate_no || row.vehicle?.driver_name }}</template>
        </el-table-column>
        <el-table-column prop="lat" label="纬度" width="120" />
        <el-table-column prop="lng" label="经度" width="120" />
        <el-table-column prop="is_arrived" label="已到达" width="80">
          <template #default="{ row }">{{ row.is_arrived ? '是' : '否' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="上报时间" />
      </el-table>
      <el-empty v-if="!loading && !locations.length" description="暂无位置数据，司机端上报后在此显示" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getLatestLocations } from '../api/locations'

const locations = ref<unknown[]>([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const res = await getLatestLocations()
    locations.value = res.data ?? []
  } catch {
    locations.value = []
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
