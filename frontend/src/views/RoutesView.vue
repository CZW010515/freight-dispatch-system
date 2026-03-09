<template>
  <div class="page">
    <div class="page-header">
      <h2>路线规划</h2>
      <p class="desc">为已分配订单规划运输路线，基于高德地图自动计算距离与时长。</p>
    </div>
    <el-card class="card">
      <div class="form-row">
        <p class="form-hint">仅显示「已分配」状态的订单，可在此为已分配订单规划路线。</p>
        <el-form :inline="true" class="plan-form">
          <el-form-item label="订单">
            <el-select v-model="orderId" placeholder="选择订单" clearable filterable class="w-order">
              <el-option
                v-for="o in orders"
                :key="o.id"
                :label="`${o.order_no} ${o.origin}→${o.destination}`"
                :value="o.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="planning" @click.prevent="planRoute">
              规划路线
            </el-button>
          </el-form-item>
        </el-form>
      </div>

      <div v-if="!amapKeyValid" class="tip tip-warn">
        请先在 <code>.env</code> 中配置 <code>VITE_AMAP_KEY</code>，否则无法使用高德地图路径规划。
      </div>

      <div v-else class="map-section">
        <div ref="mapRef" class="map-container"></div>
        <div v-if="routeResult" class="route-summary">
          <span class="route-label">距离</span>
          <span class="route-value">{{ routeResult.distance.toFixed(1) }} km</span>
          <span class="route-divider" />
          <span class="route-label">预计时长</span>
          <span class="route-value">{{ routeResult.duration.toFixed(1) }} 小时</span>
        </div>
      </div>

      <div v-if="routes.length" class="table-section">
        <div class="table-title">已规划路线</div>
        <el-table :data="routes" class="routes-table" border style="width: 100%">
          <el-table-column label="订单号" min-width="160">
            <template #default="{ row }">{{ row.order?.order_no }}</template>
          </el-table-column>
          <el-table-column prop="distance_km" label="距离(km)" min-width="140" />
          <el-table-column prop="estimated_hours" label="预计时长(h)" min-width="140" />
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="viewRouteOnMap(row)">查看路线</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { getOrders } from '../api/orders'
import { planRoute as apiPlanRoute, getRoutes, getRouteDetail } from '../api/dispatch'
import { ElMessage } from 'element-plus'
import { loadAmapScript, planDrivingRoute, geocode } from '../utils/amap'
import { AMAP_KEY } from '../config/amap'

const orderId = ref<number | undefined>()
const orders = ref<any[]>([])
const routes = ref<any[]>([])
const planning = ref(false)
const mapRef = ref<HTMLDivElement | null>(null)
const routeResult = ref<{ distance: number; duration: number } | null>(null)

const amapKeyValid = computed(() => {
  return AMAP_KEY && AMAP_KEY !== 'YOUR_AMAP_KEY'
})

const selectedOrder = computed(() => {
  if (!orderId.value) return null
  return orders.value.find((o) => o.id === orderId.value)
})

let mapInstance: any = null
let routeOverlay: any = null
let startMarker: any = null
let endMarker: any = null

async function loadRoutes() {
  try {
    const res = await getRoutes()
    routes.value = res.data?.results ?? res.data ?? []
  } catch {
    routes.value = []
  }
}

async function initMap() {
  if (!mapRef.value || !amapKeyValid.value) return
  try {
    const AMap = await loadAmapScript()
    mapInstance = new AMap.Map(mapRef.value, {
      zoom: 10,
      center: [116.397428, 39.90923],
      viewMode: '2D',
    })
  } catch {
    // 地图加载失败时静默
  }
}

onMounted(async () => {
  const res = await getOrders({ status: 'assigned', page_size: 500 })
  orders.value = res.data?.results ?? res.data ?? []
  await loadRoutes()
  await initMap()
})

async function planRoute() {
  if (!orderId.value) {
    ElMessage.warning('请选择订单')
    return
  }
  const order = selectedOrder.value
  if (!order?.origin || !order?.destination) {
    ElMessage.warning('订单缺少发货地或目的地')
    return
  }
  if (!amapKeyValid.value) {
    ElMessage.warning('请先配置高德地图 Key')
    return
  }

  planning.value = true
  routeResult.value = null
  try {
    let result: Awaited<ReturnType<typeof planDrivingRoute>>
    const start = await geocode(order.origin)
    const end = await geocode(order.destination)
    if (start && end) {
      result = await planDrivingRoute(start, end)
    } else {
      try {
        result = await planDrivingRoute(order.origin, order.destination)
      } catch {
        throw new Error('起终点无法解析，请填写更具体的地址（如：城市+街道）')
      }
    }
    const { distance, duration, waypoints } = result
    await apiPlanRoute(orderId.value, waypoints, Math.round(distance * 100) / 100, Math.round(duration * 100) / 100)
    routeResult.value = { distance, duration }
    ElMessage.success('路线已规划并保存')

    if (!mapInstance) await initMap()
    showRouteOnMap(waypoints)
    await loadRoutes()
  } catch (e: any) {
    ElMessage.error(e?.message || '路径规划失败')
  } finally {
    planning.value = false
  }
}

function showRouteOnMap(waypoints: Array<{ lat: number; lng: number }>) {
  if (!mapInstance || !waypoints?.length) return
  const AMap = (window as any).AMap
  if (!AMap) return
  if (routeOverlay) {
    mapInstance.remove(routeOverlay)
    routeOverlay = null
  }
  if (startMarker) {
    mapInstance.remove(startMarker)
    startMarker = null
  }
  if (endMarker) {
    mapInstance.remove(endMarker)
    endMarker = null
  }
  const path = waypoints.map((p) => [p.lng, p.lat])
  const start = path[0]
  const end = path[path.length - 1]

  routeOverlay = new AMap.Polyline({
    path,
    strokeColor: '#22c55e',
    strokeWeight: 8,
    strokeOpacity: 0.95,
    showDir: true,
    lineJoin: 'round',
    lineCap: 'round',
  })
  mapInstance.add(routeOverlay)

  startMarker = new AMap.Marker({
    position: start,
    content: '<div class="route-marker route-marker-start"><span>起</span></div>',
    offset: new AMap.Pixel(-18, -18),
    anchor: 'center',
  })
  mapInstance.add(startMarker)

  endMarker = new AMap.Marker({
    position: end,
    content: '<div class="route-marker route-marker-end"><span>终</span></div>',
    offset: new AMap.Pixel(-14, -36),
    anchor: 'bottom-center',
  })
  mapInstance.add(endMarker)

  mapInstance.setFitView([routeOverlay, startMarker, endMarker], false, [60, 60, 60, 60])
}

async function viewRouteOnMap(row: any) {
  const id = row.id
  if (!id) return
  if (!amapKeyValid.value) {
    ElMessage.warning('请先配置高德地图 Key')
    return
  }
  try {
    const res = await getRouteDetail(id)
    const waypoints = res.data?.waypoints
    if (!Array.isArray(waypoints) || waypoints.length === 0) {
      ElMessage.warning('该路线无轨迹数据')
      return
    }
    if (!mapInstance) await initMap()
    showRouteOnMap(waypoints)
    routeResult.value = {
      distance: Number(row.distance_km) || 0,
      duration: Number(row.estimated_hours) || 0,
    }
    ElMessage.success('已在地图上显示路线')
  } catch {
    ElMessage.error('获取路线详情失败')
  }
}
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 20px;
  width: 100%;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 6px;
  color: #1f2937;
}

.page-header .desc {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

.card {
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.card :deep(.el-card__body) {
  padding: 20px 24px;
}

.form-row {
  margin-bottom: 20px;
}

.form-hint {
  font-size: 12px;
  color: #6b7280;
  margin: 0 0 10px 0;
}

.plan-form {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.w-order {
  width: 340px;
}

.w-order :deep(.el-input__wrapper) {
  border-radius: 8px;
}

.tip {
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 16px;
}

.tip-warn {
  color: #b45309;
  background: #fffbeb;
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid #fde68a;
}

.tip code {
  background: rgba(0, 0, 0, 0.06);
  padding: 2px 6px;
  border-radius: 4px;
}

.map-section {
  margin-bottom: 20px;
}

.map-container {
  width: 100%;
  height: min(560px, 55vh);
  min-height: 420px;
  border-radius: 10px;
  overflow: hidden;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
}

.route-summary {
  margin-top: 12px;
  padding: 10px 16px;
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  border-radius: 8px;
  border: 1px solid #bfdbfe;
  display: inline-flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.route-summary .route-label {
  font-size: 12px;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.route-summary .route-value {
  font-size: 15px;
  font-weight: 600;
  color: #1d4ed8;
}

.route-divider {
  width: 1px;
  height: 16px;
  background: #93c5fd;
}

.table-section {
  margin-top: 4px;
  width: 100%;
}

.table-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 12px;
}

.routes-table {
  width: 100%;
}

.routes-table :deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

.routes-table :deep(.el-table__header th) {
  background: #f8fafc;
  color: #475569;
  font-weight: 600;
  font-size: 13px;
}
</style>
<style>
.route-marker {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  color: #fff;
  white-space: nowrap;
  user-select: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}
.route-marker span {
  position: relative;
  z-index: 1;
}
.route-marker-start {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border: 3px solid #fff;
}
.route-marker-end {
  width: 28px;
  height: 36px;
  padding-top: 4px;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: 2px solid #fff;
}
.route-marker-end span {
  transform: rotate(45deg);
}
</style>
