<template>
  <div class="page">
    <el-page-header @back="$router.push('/orders')" title="返回订单列表" />
    <el-card v-if="order" class="card">
      <template #header>
        <span>订单 {{ order.order_no }}</span>
      </template>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ statusMap[order.status] }}</el-descriptions-item>
        <el-descriptions-item label="发货地">{{ order.origin }}</el-descriptions-item>
        <el-descriptions-item label="目的地">{{ order.destination }}</el-descriptions-item>
        <el-descriptions-item label="货物描述">{{ order.cargo_desc || '-' }}</el-descriptions-item>
        <el-descriptions-item label="优先级">{{ order.priority }}</el-descriptions-item>
        <el-descriptions-item label="区域">{{ order.region_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="运费">{{ order.freight_fee ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDateTime(order.created_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getOrder } from '../api/orders'
import { formatDateTime } from '../utils/datetime'

const statusMap: Record<string, string> = {
  pending: '待分配',
  assigned: '已分配',
  in_transit: '运输中',
  delivered: '已送达',
  cancelled: '已取消',
}

const route = useRoute()
const order = ref<Record<string, any> | null>(null)

onMounted(async () => {
  const id = Number(route.params.id)
  if (id) {
    const res = await getOrder(id)
    order.value = res.data
  }
})
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card {
  border-radius: 14px;
}
</style>
