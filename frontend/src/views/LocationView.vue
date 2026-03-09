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

      <div v-if="amapKeyValid" class="map-section">
        <div ref="mapRef" class="map-container"></div>
      </div>
      <div v-else class="tip-warn">
        请配置 VITE_AMAP_KEY 以显示地图。表格数据正常展示。
      </div>

      <el-table
        :data="pageRows"
        v-loading="loading"
        border
        class="location-table"
        highlight-current-row
        @current-change="onTableCurrentChange"
      >
        <el-table-column label="车辆" min-width="140">
          <template #default="{ row }">{{ row.vehicle?.plate_no || row.vehicle?.driver_name || '—' }}</template>
        </el-table-column>
        <el-table-column prop="lat" label="纬度" min-width="120" />
        <el-table-column prop="lng" label="经度" min-width="120" />
        <el-table-column prop="is_arrived" label="已到达" min-width="90">
          <template #default="{ row }">{{ row.is_arrived ? '是' : '否' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="上报时间" min-width="180">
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
import { ref, onMounted, computed, watch, nextTick } from 'vue'
import { getLatestLocations } from '../api/locations'
import { formatDateTime } from '../utils/datetime'
import { loadAmapScript } from '../utils/amap'
import { AMAP_KEY } from '../config/amap'
import { ElMessage } from 'element-plus'

const locations = ref<unknown[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(15)
const mapRef = ref<HTMLDivElement | null>(null)

const amapKeyValid = computed(() => AMAP_KEY && AMAP_KEY !== 'YOUR_AMAP_KEY')

const total = computed(() => (Array.isArray(locations.value) ? locations.value.length : 0))
const pageRows = computed(() => {
  const arr = Array.isArray(locations.value) ? (locations.value as any[]) : []
  const start = (page.value - 1) * pageSize.value
  return arr.slice(start, start + pageSize.value)
})

let mapInstance: any = null
const markers: any[] = []
const infoWindows: any[] = []
const locationList = ref<any[]>([])

async function initMap() {
  if (!mapRef.value || !amapKeyValid.value) return
  try {
    const AMap = await loadAmapScript()
    mapInstance = new AMap.Map(mapRef.value, {
      zoom: 8,
      center: [116.397428, 39.90923],
      viewMode: '2D',
    })
  } catch {
    // 地图加载失败时静默
  }
}

function updateMapMarkers() {
  if (!mapInstance || !(window as any).AMap) return
  const AMap = (window as any).AMap
  markers.forEach((m) => m.setMap(null))
  markers.length = 0
  infoWindows.forEach((w) => w.close())
  infoWindows.length = 0
  const arr = Array.isArray(locations.value) ? (locations.value as any[]) : []
  locationList.value = arr
  if (arr.length === 0) return
  const bounds: number[][] = []
  arr.forEach((row, index) => {
    const lat = Number(row.lat)
    const lng = Number(row.lng)
    if (Number.isNaN(lat) || Number.isNaN(lng)) return
    const label = row.vehicle?.plate_no || row.vehicle?.driver_name || '未知'
    const isArrived = !!row.is_arrived
    const timeStr = row.created_at ? formatDateTime(row.created_at) : '-'
    const marker = new AMap.Marker({
      position: [lng, lat],
      title: `${label}${isArrived ? ' (已到达)' : ''}`,
      map: mapInstance,
    })
    const info = new AMap.InfoWindow({
      content: `<div class="amap-info-content"><strong>${label}</strong><br/>已到达: ${isArrived ? '是' : '否'}<br/>上报: ${timeStr}</div>`,
    })
    infoWindows.push(info)
    marker.on('click', () => {
      infoWindows.forEach((w) => w.close())
      info.open(mapInstance, marker.getPosition())
      mapInstance.setCenter(marker.getPosition())
      mapInstance.setZoom(Math.max(mapInstance.getZoom(), 14))
    })
    markers.push(marker)
    bounds.push([lng, lat])
  })
  if (bounds.length > 0 && markers.length > 0) {
    try {
      // 高德 setFitView 需传入 Overlay 数组（有 getBounds），不能传坐标数组
      mapInstance.setFitView(markers, { padding: 50 })
    } catch {
      // 自适应失败则居中并缩放
      const [lng, lat] = bounds[0]
      mapInstance.setCenter([lng, lat])
      mapInstance.setZoom(10)
    }
  }
}

function onTableCurrentChange(row: any) {
  if (!row || !mapInstance) return
  const arr = locationList.value
  const idx = arr.findIndex(
    (r) =>
      Number(r.lat) === Number(row.lat) &&
      Number(r.lng) === Number(row.lng) &&
      (r.vehicle?.plate_no || r.vehicle?.driver_name) === (row.vehicle?.plate_no || row.vehicle?.driver_name)
  )
  if (idx >= 0 && markers[idx] && infoWindows[idx]) {
    infoWindows.forEach((w) => w.close())
    mapInstance.setCenter(markers[idx].getPosition())
    mapInstance.setZoom(Math.max(mapInstance.getZoom(), 15))
    infoWindows[idx].open(mapInstance, markers[idx].getPosition())
  }
}

function normalizeLocationList(data: unknown): any[] {
  if (Array.isArray(data)) return [...data]
  if (data && typeof data === 'object') {
    const o = data as Record<string, unknown>
    if (Array.isArray(o.results)) return [...o.results]
    if (Array.isArray(o.data)) return [...o.data]
  }
  return []
}

async function load() {
  loading.value = true
  try {
    const res = await getLatestLocations()
    const list = normalizeLocationList(res.data)
    locations.value = list
    page.value = 1
    await nextTick()
    try {
      updateMapMarkers()
    } catch {
      // 地图打点失败不影响表格展示，不向外抛
    }
  } catch (e: unknown) {
    const err = e as { response?: { status?: number; data?: unknown }; message?: string }
    // 若有 200 响应体（例如重试后成功但被当作异常），仍用其数据展示
    if (err.response?.status === 200 && err.response?.data != null) {
      locations.value = normalizeLocationList(err.response.data)
      page.value = 1
      await nextTick()
      try {
        updateMapMarkers()
      } catch {}
    } else {
      locations.value = []
      const msg =
        (err.response?.data as { detail?: string })?.detail ||
        err.message ||
        '加载实时位置失败，请检查网络或权限后重试'
      ElMessage.warning(msg)
    }
  } finally {
    loading.value = false
  }
}

function onSizeChange() {
  page.value = 1
}

function onPageChange() {
  // client-side pagination
}

watch(
  locations,
  () => {
    try {
      updateMapMarkers()
    } catch {
      // 地图打点异常不影响表格
    }
  },
  { deep: true }
)

onMounted(async () => {
  await initMap()
  await load()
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
  width: 100%;
}

.location-table {
  width: 100% !important;
}

/* 表格行可点击：鼠标显示手指 */
.location-table :deep(.el-table__body tr) {
  cursor: pointer;
}

/* 轻微 hover 提示（不影响 Element 默认样式） */
.location-table :deep(.el-table__body tr:hover > td.el-table__cell) {
  background-color: #f8fafc;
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

.map-section {
  margin-bottom: 16px;
}

.map-container {
  width: 100%;
  height: min(560px, 55vh);
  min-height: 420px;
  border-radius: 8px;
  overflow: hidden;
  background: #f3f4f6;
}

.tip-warn {
  color: #f59e0b;
  background: #fffbeb;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 13px;
  margin-bottom: 16px;
}
</style>
<style>
.amap-info-content {
  padding: 8px 12px;
  font-size: 13px;
  line-height: 1.5;
  min-width: 180px;
}
</style>
