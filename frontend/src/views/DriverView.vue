<template>
  <div class="page">
    <div class="page-header">
      <h2>司机任务中心</h2>
      <p class="desc">查看分配给你的订单并上报当前位置。</p>
    </div>
    <el-card class="card">
      <h3>我的订单</h3>
      <el-table :data="orders" v-loading="loading">
        <el-table-column prop="order_no" label="订单号" width="140" />
        <el-table-column prop="origin" label="发货地" />
        <el-table-column prop="destination" label="目的地" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">{{ statusMap[row.status] }}</template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!loading && !orders.length" description="暂无分配订单" />
    </el-card>

    <el-card class="card" style="margin-top: 20px">
      <h3>上报位置</h3>
      <el-form :inline="true">
        <el-form-item label="纬度">
          <el-input-number v-model="loc.lat" :precision="6" :step="0.01" />
        </el-form-item>
        <el-form-item label="经度">
          <el-input-number v-model="loc.lng" :precision="6" :step="0.01" />
        </el-form-item>
        <el-form-item label="已到达">
          <el-switch v-model="loc.isArrived" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="report">上报</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { getMyOrders } from '../api/orders'
import { reportLocation } from '../api/locations'
import { ElMessage } from 'element-plus'

const statusMap: Record<string, string> = {
  pending: '待分配',
  assigned: '已分配',
  in_transit: '运输中',
  delivered: '已送达',
}

const orders = ref<unknown[]>([])
const loading = ref(false)
const loc = reactive({ lat: 39.9, lng: 116.4, isArrived: false })

async function load() {
  loading.value = true
  try {
    const res = await getMyOrders()
    // 兼容分页和非分页两种返回格式，确保传给 el-table 的始终是数组
    orders.value = (res.data as any)?.results ?? res.data ?? []
  } catch {
    orders.value = []
  } finally {
    loading.value = false
  }
}

async function report() {
  try {
    await reportLocation(loc.lat, loc.lng, undefined, loc.isArrived)
    ElMessage.success('上报成功')
  } catch (e: unknown) {
    ElMessage.error((e as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '上报失败')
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
