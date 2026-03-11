<template>
  <div class="page">
    <div class="page-header">
      <h2>安全审计</h2>
      <p class="desc">查看系统检测到的越权访问、认证失败、位置异常与疑似篡改等安全事件明细。</p>
    </div>

    <el-card class="card">
      <el-form :inline="true" class="toolbar">
        <el-form-item class="w-search">
          <el-input v-model="q.keyword" placeholder="用户名/路径/IP/详情关键字" clearable @clear="applyFilter" />
        </el-form-item>
        <el-form-item class="w-type">
          <el-select v-model="q.eventType" placeholder="事件类型" clearable @clear="applyFilter">
            <el-option label="认证失败" value="auth_failed" />
            <el-option label="越权/禁止访问" value="forbidden" />
            <el-option label="位置异常(跳点/超速)" value="location_anomaly" />
            <el-option label="疑似伪造到达" value="arrival_tamper" />
          </el-select>
        </el-form-item>
        <el-form-item class="w-code">
          <el-select v-model="q.statusCode" placeholder="状态码" clearable @clear="applyFilter">
            <el-option label="200" :value="200" />
            <el-option label="400" :value="400" />
            <el-option label="401" :value="401" />
            <el-option label="403" :value="403" />
            <el-option label="404" :value="404" />
            <el-option label="500" :value="500" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="load">刷新</el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        :data="pageRows"
        v-loading="loading"
        border
        style="width: 100%"
        highlight-current-row
        class="events-table"
        @row-click="openDetail"
      >
        <el-table-column prop="created_at" label="时间" min-width="190">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="event_type" label="类型" min-width="140">
          <template #default="{ row }">
            <el-tag :type="tagType(row.event_type)" effect="light">{{ typeLabel(row.event_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户" min-width="120" />
        <el-table-column prop="role" label="角色" min-width="120" />
        <el-table-column prop="ip" label="IP" min-width="140" />
        <el-table-column prop="method" label="方法" min-width="90" />
        <el-table-column prop="path" label="路径" min-width="240" show-overflow-tooltip />
        <el-table-column prop="status_code" label="状态码" min-width="100" />
        <el-table-column prop="detail" label="详情" min-width="280" show-overflow-tooltip />
      </el-table>

      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 15, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="filtered.length"
          @size-change="onSizeChange"
        />
      </div>
    </el-card>

    <el-drawer v-model="drawerOpen" title="事件详情" size="520px">
      <div v-if="current" class="detail">
        <div class="kv"><span class="k">时间</span><span class="v">{{ formatDateTime(current.created_at) }}</span></div>
        <div class="kv"><span class="k">类型</span><span class="v">{{ typeLabel(current.event_type) }}</span></div>
        <div class="kv"><span class="k">用户</span><span class="v">{{ current.username || '匿名' }}</span></div>
        <div class="kv"><span class="k">角色</span><span class="v">{{ current.role || '-' }}</span></div>
        <div class="kv"><span class="k">区域ID</span><span class="v">{{ current.region_id ?? '-' }}</span></div>
        <div class="kv"><span class="k">IP</span><span class="v">{{ current.ip }}</span></div>
        <div class="kv"><span class="k">方法</span><span class="v">{{ current.method }}</span></div>
        <div class="kv"><span class="k">路径</span><span class="v mono">{{ current.path }}</span></div>
        <div class="kv"><span class="k">状态码</span><span class="v">{{ current.status_code }}</span></div>
        <div class="kv"><span class="k">详情</span><span class="v pre">{{ current.detail || '-' }}</span></div>
      </div>
      <el-empty v-else description="请选择一条事件查看详情" />
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { getSecurityEvents } from '../api/security'
import { formatDateTime } from '../utils/datetime'

const loading = ref(false)
const events = ref<any[]>([])
const page = ref(1)
const pageSize = ref(15)

const q = reactive<{ keyword: string; eventType: string; statusCode: number | '' }>({
  keyword: '',
  eventType: '',
  statusCode: '',
})

const filtered = computed(() => {
  const kw = q.keyword.trim().toLowerCase()
  return events.value.filter((e) => {
    if (q.eventType && e.event_type !== q.eventType) return false
    if (q.statusCode !== '' && Number(e.status_code) !== Number(q.statusCode)) return false
    if (!kw) return true
    const hay = `${e.username ?? ''} ${e.path ?? ''} ${e.ip ?? ''} ${e.detail ?? ''}`.toLowerCase()
    return hay.includes(kw)
  })
})

const pageRows = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return filtered.value.slice(start, start + pageSize.value)
})

function onSizeChange() {
  page.value = 1
}

function reset() {
  q.keyword = ''
  q.eventType = ''
  q.statusCode = ''
  page.value = 1
}

function applyFilter() {
  page.value = 1
}

function typeLabel(t: string) {
  const m: Record<string, string> = {
    auth_failed: '认证失败',
    forbidden: '越权/禁止访问',
    location_anomaly: '位置异常(跳点/超速)',
    arrival_tamper: '疑似伪造到达',
  }
  return m[t] || t
}

function tagType(t: string) {
  if (t === 'forbidden' || t === 'arrival_tamper') return 'danger'
  if (t === 'auth_failed') return 'warning'
  if (t === 'location_anomaly') return 'info'
  return ''
}

const drawerOpen = ref(false)
const current = ref<any | null>(null)

function openDetail(row: any) {
  current.value = row
  drawerOpen.value = true
}

async function load() {
  loading.value = true
  try {
    const res = await getSecurityEvents(200)
    events.value = Array.isArray(res.data) ? res.data : res.data?.results ?? []
  } catch {
    events.value = []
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
  margin-bottom: 12px;
}

.w-search {
  width: 340px;
}

.w-type {
  width: 220px;
}

.w-code {
  width: 160px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.events-table :deep(.el-table__body tr) {
  cursor: pointer;
}

.detail {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.kv {
  display: grid;
  grid-template-columns: 84px 1fr;
  gap: 10px;
  font-size: 13px;
  line-height: 1.5;
}

.k {
  color: #6b7280;
}

.v {
  color: #111827;
}

.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace;
}

.pre {
  white-space: pre-wrap;
  word-break: break-word;
}
</style>

