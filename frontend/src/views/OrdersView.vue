<template>
  <div class="page">
    <div class="page-header">
      <h2>订单管理</h2>
      <p class="desc">查看并分配货运订单，合理调度车辆资源。</p>
    </div>
    <el-card class="card">
      <el-form :inline="true" class="toolbar">
        <el-form-item class="w-search">
          <el-input v-model="filters.search" placeholder="订单号/地址" clearable @clear="onSearch" />
        </el-form-item>
        <el-form-item class="w-status">
          <el-select v-model="filters.status" placeholder="状态" clearable @clear="onSearch">
            <el-option label="待分配" value="pending" />
            <el-option label="已分配" value="assigned" />
            <el-option label="运输中" value="in_transit" />
            <el-option label="已送达" value="delivered" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="onSearch">查询</el-button>
          <el-button @click="showCreate = true">新建订单</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="list" v-loading="loading" border>
        <el-table-column prop="order_no" label="订单号" width="140" />
        <el-table-column prop="origin" label="发货地" />
        <el-table-column prop="destination" label="目的地" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">{{ statusMap[row.status] }}</template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80" />
        <el-table-column prop="region_name" label="区域" width="100" />
        <el-table-column prop="assigned_vehicle" label="分配车辆/司机" min-width="160" show-overflow-tooltip />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button link type="primary" @click="$router.push(`/orders/${row.id}`)">详情</el-button>
            <el-button v-if="row.status === 'pending'" link type="primary" @click="openAssign(row)">分配</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 15, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @current-change="load"
          @size-change="onSizeChange"
        />
      </div>
    </el-card>

    <el-dialog v-model="showAssign" title="分配订单" width="420px">
      <el-form>
        <el-form-item label="选择车辆">
          <el-select v-model="assignForm.vehicleId" placeholder="请选择" style="width: 100%">
            <el-option v-for="v in vehicles" :key="v.id" :label="`${v.plate_no} - ${v.driver_name}`" :value="v.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAssign = false">取消</el-button>
        <el-button type="primary" :loading="assignLoading" @click="doAssign">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showCreate" title="新建订单" width="520px" @close="resetCreateForm">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="发货地"><el-input v-model="createForm.origin" /></el-form-item>
        <el-form-item label="目的地"><el-input v-model="createForm.destination" /></el-form-item>
        <el-form-item label="货物描述"><el-input v-model="createForm.cargo_desc" type="textarea" /></el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="createForm.priority">
            <el-option :label="'低'" :value="1" />
            <el-option :label="'普通'" :value="2" />
            <el-option :label="'高'" :value="3" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="doCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { getOrders, createOrder } from '../api/orders'
import { getVehicles } from '../api/vehicles'
import { assignOrder } from '../api/dispatch'
import { ElMessage } from 'element-plus'

const statusMap: Record<string, string> = {
  pending: '待分配',
  assigned: '已分配',
  in_transit: '运输中',
  delivered: '已送达',
  cancelled: '已取消',
}

const list = ref<unknown[]>([])
const vehicles = ref<unknown[]>([])
const loading = ref(false)
const showAssign = ref(false)
const showCreate = ref(false)
const assignLoading = ref(false)
const assignForm = reactive<{ orderId?: number; vehicleId?: number }>({})
const createForm = reactive<Record<string, unknown>>({})
const filters = reactive<{ search?: string; status?: string }>({})
const page = ref(1)
const pageSize = ref(15)
const total = ref(0)

async function load() {
  loading.value = true
  try {
    const res = await getOrders({
      search: filters.search || undefined,
      status: filters.status || undefined,
      page: page.value,
      page_size: pageSize.value,
    })
    const results = res.data?.results
    if (Array.isArray(results)) {
      list.value = results
      total.value = Number(res.data?.count ?? results.length)
    } else if (Array.isArray(res.data)) {
      list.value = res.data
      total.value = res.data.length
    } else {
      list.value = []
      total.value = 0
    }
  } catch {
    list.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function onSearch() {
  page.value = 1
  load()
}

function onSizeChange() {
  page.value = 1
  load()
}

async function loadVehicles() {
  const res = await getVehicles()
  vehicles.value = res.data?.results ?? res.data ?? []
}

function openAssign(row: { id: number }) {
  assignForm.orderId = row.id
  assignForm.vehicleId = undefined
  loadVehicles()
  showAssign.value = true
}

async function doAssign() {
  if (!assignForm.orderId || !assignForm.vehicleId) {
    ElMessage.warning('请选择车辆')
    return
  }
  assignLoading.value = true
  try {
    await assignOrder(assignForm.orderId, assignForm.vehicleId)
    ElMessage.success('分配成功')
    showAssign.value = false
    load()
  } catch (e: unknown) {
    ElMessage.error((e as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '分配失败')
  } finally {
    assignLoading.value = false
  }
}

function resetCreateForm() {
  createForm.origin = ''
  createForm.destination = ''
  createForm.cargo_desc = ''
  createForm.priority = 2
}
async function doCreate() {
  if (!createForm.origin || !createForm.destination) {
    ElMessage.warning('请填写发货地和目的地')
    return
  }
  try {
    await createOrder(createForm)
    ElMessage.success('创建成功')
    showCreate.value = false
    load()
  } catch {
    ElMessage.error('创建失败')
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
  margin-bottom: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.w-search :deep(.el-input) {
  width: 260px;
}

.w-status :deep(.el-select) {
  width: 140px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}
</style>
