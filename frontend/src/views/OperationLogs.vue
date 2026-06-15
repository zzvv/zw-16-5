<template>
  <div>
    <el-row :gutter="12" class="mb-4">
      <el-col :span="5">
        <el-select v-model="filter.operation_type" placeholder="操作类型" clearable style="width: 100%">
          <el-option v-for="t in typeList" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
      </el-col>
      <el-col :span="5">
        <el-select v-model="filter.operator_id" placeholder="操作人" clearable style="width: 100%">
          <el-option v-for="u in userList" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
        </el-select>
      </el-col>
      <el-col :span="5">
        <el-date-picker
          v-model="filter.start_date"
          type="date"
          placeholder="开始日期"
          value-format="YYYY-MM-DD"
          style="width: 100%"
        />
      </el-col>
      <el-col :span="5">
        <el-date-picker
          v-model="filter.end_date"
          type="date"
          placeholder="结束日期"
          value-format="YYYY-MM-DD"
          style="width: 100%"
        />
      </el-col>
      <el-col :span="4">
        <el-button type="primary" @click="load" :icon="Search">查询</el-button>
        <el-button @click="resetFilter" :icon="Refresh">重置</el-button>
      </el-col>
    </el-row>

    <el-table :data="logs" border v-loading="loading">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="operation_type" label="操作类型" width="140">
        <template #default="{ row }">
          <el-tag :type="tagType(row.operation_type)">{{ typeLabel(row.operation_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作人" width="120">
        <template #default="{ row }">
          {{ row.operator?.real_name || row.operator?.username || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="biz_no" label="业务单号" width="160" />
      <el-table-column prop="content" label="操作内容" min-width="300" show-overflow-tooltip />
      <el-table-column prop="created_at" label="操作时间" width="180">
        <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        background
        layout="prev, pager, next, total"
        :page-size="pageSize"
        :current-page="currentPage"
        :total="total"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import request from '../api/request.js'

const loading = ref(false)
const logs = ref([])
const typeList = ref([])
const userList = ref([])
const filter = ref({ operation_type: '', operator_id: '', start_date: '', end_date: '' })
const currentPage = ref(1)
const pageSize = 20
const total = ref(0)

function formatDateTime(d) {
  if (!d) return '-'
  const date = new Date(d)
  return date.toLocaleString('zh-CN', { hour12: false })
}

function typeLabel(t) {
  const map = {}
  typeList.value.forEach(item => { map[item.value] = item.label })
  return map[t] || t
}

function tagType(t) {
  if (t.startsWith('inbound')) return 'success'
  if (t.startsWith('outbound')) return 'warning'
  if (t.startsWith('inventory')) return ''
  if (t.startsWith('pick')) return 'primary'
  return 'info'
}

async function load() {
  loading.value = true
  const params = {
    skip: (currentPage.value - 1) * pageSize,
    limit: pageSize,
  }
  if (filter.value.operation_type) params.operation_type = filter.value.operation_type
  if (filter.value.operator_id) params.operator_id = filter.value.operator_id
  if (filter.value.start_date) params.start_date = filter.value.start_date
  if (filter.value.end_date) params.end_date = filter.value.end_date
  logs.value = await request.get('/operation-logs', { params })
  loading.value = false
}

function handlePageChange(page) {
  currentPage.value = page
  load()
}

function resetFilter() {
  filter.value = { operation_type: '', operator_id: '', start_date: '', end_date: '' }
  currentPage.value = 1
  load()
}

onMounted(async () => {
  typeList.value = await request.get('/operation-logs/types')
  userList.value = await request.get('/users')
  load()
})
</script>

<style scoped>
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.mb-4 {
  margin-bottom: 16px;
}
</style>
