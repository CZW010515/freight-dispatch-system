<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h2>{{ pageTitle }}</h2>
        <p class="desc">{{ pageDesc }}</p>
      </div>
      <div class="welcome">
        <span class="welcome-label">欢迎回来</span>
        <span class="welcome-name">{{ auth.user?.username }}</span>
      </div>
    </div>

    <el-row v-if="auth.isDispatcher || auth.isAdmin" :gutter="16" class="stat-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card pending">
          <div class="stat">
            <span class="label">待分配订单</span>
            <span class="val">{{ stats.pending }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card transit">
          <div class="stat">
            <span class="label">运输中</span>
            <span class="val">{{ stats.in_transit }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card vehicles">
          <div class="stat">
            <span class="label">可用车辆</span>
            <span class="val">{{ stats.vehicles }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card safe">
          <div class="stat">
            <span class="label">系统状态</span>
            <span class="val small">安全运行中</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 调度员/管理员仪表盘 -->
    <template v-if="auth.isDispatcher || auth.isAdmin">
      <el-row :gutter="16" class="chart-row">
        <el-col :span="16">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>订单&车辆关键指标</span>
                <span class="sub">待分配 / 运输中 / 可用车辆</span>
              </div>
            </template>
            <div ref="barMainRef" class="chart"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>订单状态占比</span>
                <span class="sub">pending/assigned/in_transit/delivered</span>
              </div>
            </template>
            <div ref="pieStatusRef" class="chart chart-sm"></div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="8">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>订单优先级分布</span>
                <span class="sub">低 / 普通 / 高</span>
              </div>
            </template>
            <div ref="barPriorityRef" class="chart chart-sm"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>调度操作统计</span>
                <span class="sub">来自调度记录（assign/update_status）</span>
              </div>
            </template>
            <div ref="barDispatchRef" class="chart chart-sm"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>区域订单分布</span>
                <span class="sub">管理员/全区域调度员可见更完整</span>
              </div>
            </template>
            <div ref="barRegionRef" class="chart chart-sm"></div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card safe">
            <div class="stat">
              <span class="label">24小时越权(403)</span>
              <span class="val">{{ securityStats.forbidden24h }}</span>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card pending">
            <div class="stat">
              <span class="label">24小时认证失败(401)</span>
              <span class="val">{{ securityStats.authFailed24h }}</span>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card vehicles">
            <div class="stat">
              <span class="label">位置异常Top</span>
              <span class="val small">超速/瞬移</span>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="16">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>最新位置上报（到达标记）</span>
                <span class="sub">来自 /locations/latest</span>
              </div>
            </template>
            <div ref="pieArrivedRef" class="chart"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>安全事件趋势</span>
                <span class="sub">近7天 401/403 事件总量</span>
              </div>
            </template>
            <div ref="lineAuditTrendRef" class="chart"></div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>位置异常车辆 Top</span>
                <span class="sub">基于最近轨迹：超速(speed&gt;100) + 瞬移(10km/10min)</span>
              </div>
            </template>
            <div ref="barAnomalyTopRef" class="chart"></div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>24小时内高频异常接口</span>
                <span class="sub">Top paths（包含状态码）</span>
              </div>
            </template>
            <div ref="barForbiddenPathsRef" class="chart"></div>
          </el-card>
        </el-col>
      </el-row>

    </template>

    <!-- 司机仪表盘 -->
    <template v-else>
      <el-row :gutter="16" class="chart-row">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card vehicles">
            <div class="stat">
              <span class="label">我的订单数</span>
              <span class="val">{{ driverStats.total }}</span>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card transit">
            <div class="stat">
              <span class="label">运输中</span>
              <span class="val">{{ driverStats.in_transit }}</span>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card pending">
            <div class="stat">
              <span class="label">已分配待出发</span>
              <span class="val">{{ driverStats.assigned }}</span>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>我的订单状态</span>
                <span class="sub">assigned/in_transit/delivered</span>
              </div>
            </template>
            <div ref="driverPieStatusRef" class="chart"></div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span>我的订单优先级</span>
                <span class="sub">低/普通/高</span>
              </div>
            </template>
            <div ref="driverBarPriorityRef" class="chart"></div>
          </el-card>
        </el-col>
      </el-row>

    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useAuthStore } from '../stores/auth'
import { getOrders, getMyOrders } from '../api/orders'
import { getVehicles } from '../api/vehicles'
import { getDispatchRecords } from '../api/dispatch'
import { getLatestLocations, getRecentLocations } from '../api/locations'
import { getSecuritySummary, getSecurityEvents } from '../api/security'

const auth = useAuthStore()
const stats = ref({ pending: 0, in_transit: 0, vehicles: 0 })
const driverStats = ref({ total: 0, assigned: 0, in_transit: 0, delivered: 0 })
const securityStats = ref({ forbidden24h: 0, authFailed24h: 0 })

const pageTitle = computed(() => {
  if (auth.isAdmin) return '管理端仪表盘'
  if (auth.isDispatcher) return '调度端仪表盘'
  return '司机端仪表盘'
})
const pageDesc = computed(() => {
  if (auth.isAdmin || auth.isDispatcher) return '基于当前数据生成的运营与安全概览，多维度辅助调度决策。'
  return '查看你的订单状态与优先级分布，保持合规上报位置。'
})

type ChartKey =
  | 'barMain'
  | 'pieStatus'
  | 'barPriority'
  | 'barDispatch'
  | 'pieArrived'
  | 'barRegion'
  | 'driverPieStatus'
  | 'driverBarPriority'
  | 'barAnomalyTop'
  | 'lineAuditTrend'
  | 'barForbiddenPaths'

const barMainRef = ref<HTMLDivElement | null>(null)
const pieStatusRef = ref<HTMLDivElement | null>(null)
const barPriorityRef = ref<HTMLDivElement | null>(null)
const barDispatchRef = ref<HTMLDivElement | null>(null)
const pieArrivedRef = ref<HTMLDivElement | null>(null)
const barRegionRef = ref<HTMLDivElement | null>(null)
const driverPieStatusRef = ref<HTMLDivElement | null>(null)
const driverBarPriorityRef = ref<HTMLDivElement | null>(null)
const barAnomalyTopRef = ref<HTMLDivElement | null>(null)
const lineAuditTrendRef = ref<HTMLDivElement | null>(null)
const barForbiddenPathsRef = ref<HTMLDivElement | null>(null)

const chartInstances: Partial<Record<ChartKey, echarts.ECharts>> = {}

function ensureChart(key: ChartKey, el: HTMLDivElement | null) {
  if (!el) return null
  if (!chartInstances[key]) {
    chartInstances[key] = echarts.init(el)
  }
  return chartInstances[key]!
}

function safeArray<T>(data: any): T[] {
  const v = data?.results ?? data ?? []
  return Array.isArray(v) ? v : []
}

function countBy<T extends Record<string, any>>(arr: T[], key: keyof T) {
  const m = new Map<string, number>()
  for (const item of arr) {
    const k = String(item[key] ?? '')
    m.set(k, (m.get(k) ?? 0) + 1)
  }
  return m
}

function renderDispatcherCharts(data: {
  orders: any[]
  vehicles: any[]
  records: any[]
  locations: any[]
  recentLocations: any[]
  auditSummary: any
}) {
  // 主柱图
  ensureChart('barMain', barMainRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['待分配订单', '运输中订单', '可用车辆'], axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    series: [
      {
        name: '数量',
        type: 'bar',
        data: [stats.value.pending, stats.value.in_transit, stats.value.vehicles],
        barWidth: 36,
        itemStyle: {
          borderRadius: [10, 10, 0, 0],
          color: (params: any) => ['#f97316', '#22c55e', '#3b82f6'][params.dataIndex] || '#3b82f6',
        },
      },
    ],
  })

  // 订单状态饼图
  const statusMap = countBy(data.orders, 'status')
  const statusLabel: Record<string, string> = {
    pending: '待分配',
    assigned: '已分配',
    in_transit: '运输中',
    delivered: '已送达',
    cancelled: '已取消',
  }
  ensureChart('pieStatus', pieStatusRef.value)?.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, left: 'center' },
    series: [
      {
        type: 'pie',
        radius: ['45%', '70%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 700 } },
        data: Array.from(statusMap.entries()).map(([k, v]) => ({ name: statusLabel[k] || k, value: v })),
      },
    ],
  })

  // 优先级柱图
  const pMap = countBy(data.orders, 'priority')
  const p1 = pMap.get('1') ?? 0
  const p2 = pMap.get('2') ?? 0
  const p3 = pMap.get('3') ?? 0
  ensureChart('barPriority', barPriorityRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['低', '普通', '高'], axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [
      {
        type: 'bar',
        data: [p1, p2, p3],
        barWidth: 28,
        itemStyle: { borderRadius: [8, 8, 0, 0], color: '#6366f1' },
      },
    ],
  })

  // 调度记录操作统计
  const actionMap = countBy(data.records, 'action')
  const assign = actionMap.get('assign') ?? 0
  const update = actionMap.get('update_status') ?? 0
  const cancel = actionMap.get('cancel') ?? 0
  ensureChart('barDispatch', barDispatchRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['分配', '状态变更', '取消'], axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [
      {
        type: 'bar',
        data: [assign, update, cancel],
        barWidth: 28,
        itemStyle: { borderRadius: [8, 8, 0, 0], color: '#0ea5e9' },
      },
    ],
  })

  // 到达标记统计（latest locations）
  const arrived = data.locations.filter((x) => !!x.is_arrived).length
  const notArrived = Math.max(0, data.locations.length - arrived)
  ensureChart('pieArrived', pieArrivedRef.value)?.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, left: 'center' },
    series: [
      {
        type: 'pie',
        radius: ['40%', '72%'],
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        data: [
          { name: '已到达', value: arrived, itemStyle: { color: '#22c55e' } },
          { name: '未到达', value: notArrived, itemStyle: { color: '#f97316' } },
        ],
      },
    ],
  })

  // 区域订单分布（如果接口返回里带 region_name）
  const rMap = new Map<string, number>()
  for (const o of data.orders) {
    const name = String(o.region_name ?? '未知')
    rMap.set(name, (rMap.get(name) ?? 0) + 1)
  }
  const regionNames = Array.from(rMap.keys()).slice(0, 8)
  ensureChart('barRegion', barRegionRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: regionNames, axisLabel: { rotate: 20 }, axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 50 },
    series: [
      {
        type: 'bar',
        data: regionNames.map((n) => rMap.get(n) ?? 0),
        barWidth: 22,
        itemStyle: { borderRadius: [8, 8, 0, 0], color: '#a855f7' },
      },
    ],
  })

  // 位置异常检测：TopN 车辆（基于 recentLocations 简单规则）
  // 规则：超速次数（speed>100）+ “瞬移”次数（两点距离>10km 且间隔<10min）
  const byVehicle = new Map<string, any[]>()
  for (const log of data.recentLocations) {
    const plate = log.vehicle?.plate_no || 'UNKNOWN'
    if (!byVehicle.has(plate)) byVehicle.set(plate, [])
    byVehicle.get(plate)!.push(log)
  }
  const anomalyScores: { plate: string; speedCnt: number; jumpCnt: number; score: number }[] = []
  for (const [plate, logs] of byVehicle.entries()) {
    const sorted = logs
      .slice()
      .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime())
    let speedCnt = 0
    let jumpCnt = 0
    for (let i = 0; i < sorted.length; i++) {
      const sp = Number(sorted[i].speed ?? 0)
      if (sp > 100) speedCnt++
      if (i > 0) {
        const t1 = new Date(sorted[i - 1].created_at).getTime()
        const t2 = new Date(sorted[i].created_at).getTime()
        const dtMin = Math.max(0.001, (t2 - t1) / 60000)
        if (dtMin <= 10) {
          const lat1 = Number(sorted[i - 1].lat)
          const lon1 = Number(sorted[i - 1].lng)
          const lat2 = Number(sorted[i].lat)
          const lon2 = Number(sorted[i].lng)
          const d = haversineKm(lat1, lon1, lat2, lon2)
          if (d > 10) jumpCnt++
        }
      }
    }
    const score = speedCnt * 1 + jumpCnt * 3
    if (score > 0) anomalyScores.push({ plate, speedCnt, jumpCnt, score })
  }
  anomalyScores.sort((a, b) => b.score - a.score)
  const top = anomalyScores.slice(0, 8)
  ensureChart('barAnomalyTop', barAnomalyTopRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: top.map((x) => x.plate),
      axisLabel: { rotate: 20 },
      axisTick: { show: false },
    },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 50 },
    series: [
      {
        type: 'bar',
        data: top.map((x) => x.score),
        barWidth: 22,
        itemStyle: { borderRadius: [8, 8, 0, 0], color: '#ef4444' },
      },
    ],
  })

  // 安全审计趋势（7天）
  const trend = Array.isArray(data.auditSummary?.trend_7d) ? data.auditSummary.trend_7d : []
  const days = trend.map((x: any) => String(x.day))
  const counts = trend.map((x: any) => Number(x.count ?? 0))
  ensureChart('lineAuditTrend', lineAuditTrendRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: days, axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [
      {
        type: 'line',
        data: counts,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { width: 3, color: '#f59e0b' },
        itemStyle: { color: '#f59e0b' },
        areaStyle: { opacity: 0.15 },
      },
    ],
  })

  // 24小时内 Top forbidden paths
  const topPaths = Array.isArray(data.auditSummary?.top_paths_24h) ? data.auditSummary.top_paths_24h : []
  const pathNames = topPaths.map((x: any) => `${x.status_code} ${x.path}`)
  const pathCounts = topPaths.map((x: any) => Number(x.count ?? 0))
  ensureChart('barForbiddenPaths', barForbiddenPathsRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: pathNames, axisLabel: { rotate: 25 }, axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 80 },
    series: [
      {
        type: 'bar',
        data: pathCounts,
        barWidth: 18,
        itemStyle: { borderRadius: [8, 8, 0, 0], color: '#64748b' },
      },
    ],
  })
}

function renderDriverCharts(myOrders: any[]) {
  const statusMap = countBy(myOrders, 'status')
  const label: Record<string, string> = {
    assigned: '已分配',
    in_transit: '运输中',
    delivered: '已送达',
    pending: '待分配',
  }
  ensureChart('driverPieStatus', driverPieStatusRef.value)?.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, left: 'center' },
    series: [
      {
        type: 'pie',
        radius: ['45%', '70%'],
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        data: Array.from(statusMap.entries()).map(([k, v]) => ({ name: label[k] || k, value: v })),
      },
    ],
  })

  const pMap = countBy(myOrders, 'priority')
  ensureChart('driverBarPriority', driverBarPriorityRef.value)?.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['低', '普通', '高'], axisTick: { show: false } },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [
      {
        type: 'bar',
        data: [pMap.get('1') ?? 0, pMap.get('2') ?? 0, pMap.get('3') ?? 0],
        barWidth: 32,
        itemStyle: { borderRadius: [10, 10, 0, 0], color: '#3b82f6' },
      },
    ],
  })
}

function haversineKm(lat1: number, lon1: number, lat2: number, lon2: number) {
  const toRad = (v: number) => (v * Math.PI) / 180
  const R = 6371
  const dLat = toRad(lat2 - lat1)
  const dLon = toRad(lon2 - lon1)
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2)
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
  return R * c
}

function resizeAll() {
  Object.values(chartInstances).forEach((c) => c?.resize())
}

onMounted(async () => {
  try {
    if (auth.isDispatcher || auth.isAdmin) {
      const [ordersRes, vehiclesRes, recordsRes, locationsRes, recentLocRes, auditSummaryRes] = await Promise.all([
        getOrders(),
        getVehicles(),
        getDispatchRecords(),
        getLatestLocations(),
        getRecentLocations(800),
        getSecuritySummary(),
      ])
      const orders = safeArray<any>(ordersRes.data)
      const vehicles = safeArray<any>(vehiclesRes.data)
      const records = safeArray<any>(recordsRes.data)
      const locations = safeArray<any>(locationsRes.data)
      const recentLocations = safeArray<any>(recentLocRes.data)
      const auditSummary = auditSummaryRes.data

      securityStats.value.forbidden24h = Number(auditSummary?.forbidden_24h ?? 0)
      securityStats.value.authFailed24h = Number(auditSummary?.auth_failed_24h ?? 0)

      stats.value.pending = orders.filter((o) => o.status === 'pending').length
      stats.value.in_transit = orders.filter((o) => o.status === 'in_transit').length
      stats.value.vehicles = vehicles.length

      await nextTick()
      renderDispatcherCharts({ orders, vehicles, records, locations, recentLocations, auditSummary })
      resizeAll()
    } else {
      const myOrdersRes = await getMyOrders()
      const myOrders = safeArray<any>(myOrdersRes.data)
      driverStats.value.total = myOrders.length
      driverStats.value.assigned = myOrders.filter((o) => o.status === 'assigned').length
      driverStats.value.in_transit = myOrders.filter((o) => o.status === 'in_transit').length
      driverStats.value.delivered = myOrders.filter((o) => o.status === 'delivered').length

      await nextTick()
      renderDriverCharts(myOrders)
      resizeAll()
    }
  } catch {}

  window.addEventListener('resize', resizeAll)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeAll)
  Object.values(chartInstances).forEach((c) => c?.dispose())
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  padding: 4px 0;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 6px 0;
  color: #1f2937;
  letter-spacing: -0.02em;
}

.desc {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

.welcome {
  text-align: right;
}

.welcome-label {
  font-size: 12px;
  color: #9ca3af;
  display: block;
  margin-bottom: 2px;
}

.welcome-name {
  font-size: 16px;
  font-weight: 600;
  color: #374151;
}

.stat-row {
  margin-top: 16px;
}

.stat-row :deep(.el-card) {
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-row :deep(.el-card:hover) {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
}

.stat-card .stat {
  padding: 2px 0;
}

.stat {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label {
  color: #6b7280;
  font-size: 13px;
  font-weight: 500;
}

.val {
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #111827;
}

.val.small {
  font-size: 16px;
  font-weight: 600;
  color: #059669;
}

/* 统计卡片 - 更柔和、有层次 */
.pending :deep(.el-card__body) {
  background: linear-gradient(145deg, #fff7ed 0%, #ffedd5 100%);
  border-left: 3px solid #f97316;
}

.transit :deep(.el-card__body) {
  background: linear-gradient(145deg, #f0fdf4 0%, #dcfce7 100%);
  border-left: 3px solid #22c55e;
}

.vehicles :deep(.el-card__body) {
  background: linear-gradient(145deg, #eff6ff 0%, #dbeafe 100%);
  border-left: 3px solid #3b82f6;
}

.safe :deep(.el-card__body) {
  background: linear-gradient(145deg, #fafafa 0%, #f3f4f6 100%);
  border-left: 3px solid #10b981;
}

.chart-row {
  margin-top: 4px;
}

.chart-card {
  height: 100%;
}

.chart {
  width: 100%;
  height: 320px;
}

.chart-sm {
  height: 240px;
}

.card-header {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.card-header .sub {
  font-size: 12px;
  color: #9ca3af;
}

.chart-row :deep(.el-col) {
  display: flex;
}

.chart-row :deep(.el-card) {
  flex: 1;
  border-radius: 14px;
}

.chart-card {
  min-height: 360px;
}

.chart {
  width: 100%;
  height: 300px;
}

.chart-sm {
  height: 240px;
}
</style>
