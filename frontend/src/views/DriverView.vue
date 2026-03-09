<template>
  <div class="page">
    <div class="page-header">
      <h2>司机任务中心</h2>
      <p class="desc">查看分配给你的订单并上报当前位置。</p>
    </div>
    <el-card class="card">
      <h3>我的订单</h3>
      <div v-if="myVehicle" class="driver-meta">
        <span class="driver-meta-label">当前车辆</span>
        <span class="driver-meta-value">{{ myVehicle.plate_no }}</span>
        <span v-if="myVehicle.driver_name" class="driver-meta-sub">（{{ myVehicle.driver_name }}）</span>
      </div>
      <el-table :data="orders" v-loading="loading" border>
        <el-table-column prop="order_no" label="订单号" width="140" />
        <el-table-column prop="origin" label="发货地" />
        <el-table-column prop="destination" label="目的地" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">{{ statusMap[row.status] }}</template>
        </el-table-column>
      </el-table>
      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 15, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          :total="total"
          @current-change="load"
          @size-change="onSizeChange"
        />
      </div>
      <el-empty v-if="!loading && !orders.length" description="暂无分配订单" />
    </el-card>

    <el-card class="card card-report">
      <h3>上报位置</h3>
      <el-form :inline="true" class="report-form">
        <el-form-item label="订单">
          <el-select v-model="reportOrderId" placeholder="选择订单" filterable class="w-order">
            <el-option
              v-for="o in orders"
              :key="(o as any).id"
              :label="`${(o as any).order_no} ${(o as any).origin}→${(o as any).destination}`"
              :value="(o as any).id"
            />
          </el-select>
        </el-form-item>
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
      <div v-if="amapKeyValid" class="driver-map-wrap">
        <div ref="driverMapRef" class="driver-map"></div>
        <p class="map-tip">点击地图可选取上报坐标</p>
        <el-button size="small" :loading="locating" @click="useMyLocation">定位到当前位置</el-button>
      </div>
      <div v-else class="map-tip map-tip-warn">请配置 VITE_AMAP_KEY 以使用地图选点</div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch, computed, nextTick } from 'vue'
import { getMyOrdersPaged } from '../api/orders'
import { reportLocation } from '../api/locations'
import { getMyVehicles } from '../api/vehicles'
import { ElMessage } from 'element-plus'
import { loadAmapScript } from '../utils/amap'
import { AMAP_KEY } from '../config/amap'

const statusMap: Record<string, string> = {
  pending: '待分配',
  assigned: '已分配',
  in_transit: '运输中',
  delivered: '已送达',
}

const orders = ref<unknown[]>([])
const myVehicle = ref<any | null>(null)
const reportOrderId = ref<number | null>(null)
const loading = ref(false)
const loc = reactive({ lat: 39.9, lng: 116.4, isArrived: false })
const page = ref(1)
const pageSize = ref(15)
const total = ref(0)
const driverMapRef = ref<HTMLDivElement | null>(null)
const driverMapReady = ref(false)
const locating = ref(false)
const amapKeyValid = computed(() => AMAP_KEY && AMAP_KEY !== 'YOUR_AMAP_KEY')
let driverMapInstance: any = null
let driverMarker: any = null

async function load() {
  loading.value = true
  try {
    const res = await getMyOrdersPaged({ page: page.value, page_size: pageSize.value })
    const results = (res.data as any)?.results
    if (Array.isArray(results)) {
      orders.value = results
      total.value = Number((res.data as any)?.count ?? results.length)
      if (!reportOrderId.value && results.length) reportOrderId.value = results[0].id
    } else if (Array.isArray((res.data as any))) {
      orders.value = res.data as any
      total.value = (res.data as any).length
      if (!reportOrderId.value && (res.data as any).length) reportOrderId.value = (res.data as any)[0].id
    } else {
      orders.value = []
      total.value = 0
    }
  } catch {
    orders.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function loadMyVehicle() {
  try {
    const res = await getMyVehicles()
    const data = (res.data as any) ?? []
    const list = Array.isArray(data?.results) ? data.results : Array.isArray(data) ? data : []
    myVehicle.value = list.length ? list[0] : null
  } catch {
    myVehicle.value = null
  }
}

function onSizeChange() {
  page.value = 1
  load()
}

async function report() {
  try {
    await reportLocation(loc.lat, loc.lng, undefined, loc.isArrived, reportOrderId.value || undefined)
    ElMessage.success('上报成功')
  } catch (e: unknown) {
    ElMessage.error((e as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '上报失败')
  }
}

async function initDriverMap() {
  if (!amapKeyValid.value) return
  await nextTick()
  if (!driverMapRef.value) return
  try {
    const AMap = await loadAmapScript()
    driverMapInstance = new AMap.Map(driverMapRef.value, {
      zoom: 12,
      center: [loc.lng, loc.lat],
      viewMode: '2D',
    })
    driverMarker = new AMap.Marker({ position: [loc.lng, loc.lat], map: driverMapInstance })
    driverMapInstance.on('click', (e: any) => {
      const lng = e.lnglat.getLng()
      const lat = e.lnglat.getLat()
      loc.lng = Math.round(lng * 1e6) / 1e6
      loc.lat = Math.round(lat * 1e6) / 1e6
      driverMarker.setPosition([lng, lat])
    })
    driverMapReady.value = true
  } catch {
    driverMapReady.value = false
  }
}

watch(() => [loc.lat, loc.lng], () => {
  if (driverMarker && driverMapInstance) {
    driverMarker.setPosition([loc.lng, loc.lat])
    driverMapInstance.setCenter([loc.lng, loc.lat])
  }
}, { deep: true })

function useMyLocation() {
  if (!navigator.geolocation) {
    ElMessage.warning('当前浏览器不支持定位')
    return
  }
  locating.value = true
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      loc.lat = Math.round(pos.coords.latitude * 1e6) / 1e6
      loc.lng = Math.round(pos.coords.longitude * 1e6) / 1e6
      ElMessage.success('已填入当前坐标')
      locating.value = false
    },
    () => {
      ElMessage.error('定位失败，请检查权限或网络')
      locating.value = false
    }
  )
}

onMounted(async () => {
  load()
  await loadMyVehicle()
  await initDriverMap()
})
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

.driver-meta {
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-size: 13px;
  color: #4b5563;
  margin-bottom: 10px;
}

.driver-meta-label {
  font-weight: 600;
  color: #6b7280;
}

.driver-meta-value {
  font-weight: 600;
  color: #111827;
}

.driver-meta-sub {
  color: #9ca3af;
}

.w-order {
  width: 360px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.card-report h3 {
  margin-bottom: 12px;
}

.report-form {
  margin-bottom: 12px;
}

.driver-map-wrap {
  margin-top: 12px;
}

.driver-map {
  width: 100%;
  height: min(560px, 55vh);
  min-height: 380px;
  border-radius: 8px;
  overflow: hidden;
  background: #f3f4f6;
}

.map-tip {
  font-size: 12px;
  color: #6b7280;
  margin: 8px 0;
}

.map-tip-warn {
  color: #f59e0b;
  background: #fffbeb;
  padding: 12px 16px;
  border-radius: 8px;
  margin-top: 12px;
}

.card-report {
  margin-top: 20px;
}
</style>
