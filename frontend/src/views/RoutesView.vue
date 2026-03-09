<template>
  <div class="page">
    <div class="page-header">
      <h2>路线规划</h2>
      <p class="desc">为已分配订单规划运输路线，预估距离与时长。</p>
    </div>
    <el-card class="card">
      <el-form :inline="true">
        <el-form-item label="订单">
          <el-select v-model="orderId" placeholder="选择订单" clearable filterable class="w-order">
            <el-option v-for="o in orders" :key="o.id" :label="`${o.order_no} ${o.origin}→${o.destination}`" :value="o.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="planRoute">规划路线</el-button>
        </el-form-item>
      </el-form>
      <p class="tip">选择已分配订单后，可录入途经点与预计距离、时长。实际项目可对接高德/百度地图 API 获取路线。</p>
      <el-table v-if="routes.length" :data="routes" style="margin-top: 16px" border>
        <el-table-column prop="order.order_no" label="订单号" />
        <el-table-column prop="distance_km" label="距离(km)" />
        <el-table-column prop="estimated_hours" label="预计时长(h)" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getOrders } from '../api/orders'
import { planRoute as apiPlanRoute } from '../api/dispatch'
import { ElMessage } from 'element-plus'

const orderId = ref<number | undefined>()
const orders = ref<unknown[]>([])
const routes = ref<unknown[]>([])

onMounted(async () => {
  const res = await getOrders({ status: 'assigned' })
  orders.value = res.data?.results ?? res.data ?? []
})

async function planRoute() {
  if (!orderId.value) {
    ElMessage.warning('请选择订单')
    return
  }
  try {
    await apiPlanRoute(orderId.value, [], 100, 2)
    ElMessage.success('路线已保存')
  } catch {
    ElMessage.error('保存失败')
  }
}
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

.tip {
  color: #999;
  font-size: 12px;
  margin-top: 8px;
}

.w-order {
  width: 320px;
}
</style>
