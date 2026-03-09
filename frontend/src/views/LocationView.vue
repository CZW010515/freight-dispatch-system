<template>
  <div class="page">
    <div class="page-header">
      <h2>实时位置</h2>
      <p class="desc">查看各车辆最新上报位置，辅助调度监控。</p>
    </div>
    <el-card class="card">
      <div class="toolbar">
        <el-button @click="load">刷新</el-button>
      </div>
      <el-table :data="pageRows" v-loading="loading" border style="width: 100%">
        <el-table-column label="车辆" width="120">
          <template #default="{ row }">{{ row.vehicle?.plate_no || row.vehicle?.driver_name }}</template>
        </el-table-column>
        <el-table-column prop="lat" label="纬度" width="120" />
        <el-table-column prop="lng" label="经度" width="120" />
        <el-table-column prop="is_arrived" label="已到达" width="80">
          <template #default="{ row }">{{ row.is_arrived ? '是' : '否' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="上报时间" width="190">
          <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 15, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          :total="total"
          @current-change="onPageChange"
          @size-change="onSizeChange"
        />
      </div>
      <el-empty v-if="!loading && !total" description="暂无位置数据，司机端上报后在此显示" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { getLatestLocations } from '../api/locations'
import { formatDateTime } from '../utils/datetime'

const locations = ref<unknown[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(15)
const total = computed(() => (Array.isArray(locations.value) ? locations.value.length : 0))
const pageRows = computed(() => {
  const arr = Array.isArray(locations.value) ? (locations.value as any[]) : []
  const start = (page.value - 1) * pageSize.value
  return arr.slice(start, start + pageSize.value)
})

async function load() {
  loading.value = true
  try {
    const res = await getLatestLocations()
    locations.value = res.data ?? []
    page.value = 1
  } catch {
    locations.value = []
  } finally {
    loading.value = false
  }
}

function onSizeChange() {
  page.value = 1
}

function onPageChange() {
  // client-side pagination, nothing else to do
}

onMounted(load)
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  width: 100%;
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

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}
</style>
