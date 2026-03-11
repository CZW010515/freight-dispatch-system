<template>
  <div class="page">
    <div class="page-header">
      <h2>调度记录</h2>
      <p class="desc">审计每一次调度操作，追踪订单分配与状态变更。</p>
    </div>
    <el-card class="card">
      <el-table :data="records" v-loading="loading" border style="width: 100%">
        <el-table-column label="订单号" width="300">
          <template #default="{ row }">{{ row.order?.order_no }}</template>
        </el-table-column>
        <el-table-column label="车辆" width="300">
          <template #default="{ row }">{{ row.vehicle?.plate_no }}</template>
        </el-table-column>
        <el-table-column prop="action" label="操作" width="120" />
        <el-table-column prop="detail" label="详情" min-width="260" show-overflow-tooltip />
        <el-table-column prop="created_at" label="时间">
          <template #default="{ row }">{{
            formatDateTime(row.created_at)
          }}</template>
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { getDispatchRecords } from "../api/dispatch";
import { formatDateTime } from "../utils/datetime";

const records = ref<unknown[]>([]);
const loading = ref(false);
const page = ref(1);
const pageSize = ref(15);
const total = ref(0);

async function load() {
  loading.value = true;
  try {
    const res = await getDispatchRecords({
      page: page.value,
      page_size: pageSize.value,
    });
    const results = res.data?.results;
    if (Array.isArray(results)) {
      records.value = results;
      total.value = Number(res.data?.count ?? results.length);
    } else if (Array.isArray(res.data)) {
      records.value = res.data;
      total.value = res.data.length;
    } else {
      records.value = [];
      total.value = 0;
    }
  } catch {
    records.value = [];
    total.value = 0;
  } finally {
    loading.value = false;
  }
}

function onSizeChange() {
  page.value = 1;
  load();
}

onMounted(load);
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

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}
</style>
