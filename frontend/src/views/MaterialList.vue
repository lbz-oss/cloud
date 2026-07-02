<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listMaterials, type MaterialItem } from '@/api/materials'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()

const items = ref<MaterialItem[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const keyword = ref('')
const loading = ref(false)

async function fetchMaterials() {
  loading.value = true
  try {
    const res = await listMaterials({
      page: page.value,
      size: size.value,
      keyword: keyword.value || undefined,
    })
    items.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchMaterials()
}

function handlePageChange(p: number) {
  page.value = p
  fetchMaterials()
}

function goDetail(id: number) {
  router.push(`/materials/${id}`)
}

function formatSize(bytes: number | null): string {
  if (bytes == null) return '未知'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

onMounted(fetchMaterials)
</script>

<template>
  <div class="material-list">
    <!-- 搜索栏 -->
    <el-card class="search-card" shadow="never">
      <el-input
        v-model="keyword"
        placeholder="搜索资料标题或描述..."
        :prefix-icon="Search"
        clearable
        size="large"
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #append>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </template>
      </el-input>
    </el-card>

    <!-- 资料卡片列表 -->
    <el-card v-loading="loading" shadow="never" class="list-card">
      <template v-if="items.length === 0 && !loading">
        <el-empty description="暂无资料">
          <el-button type="primary" @click="router.push('/upload')">上传第一份资料</el-button>
        </el-empty>
      </template>

      <div v-else class="card-grid">
        <div
          v-for="item in items"
          :key="item.id"
          class="material-card"
          @click="goDetail(item.id)"
        >
          <div class="card-body">
            <h3 class="card-title">{{ item.title }}</h3>
            <p class="card-desc">{{ item.description || '暂无描述' }}</p>
          </div>
          <div class="card-footer">
            <span class="card-meta">
              👤 {{ item.uploader_name || '未知' }}
            </span>
            <span class="card-meta">⬇ {{ item.download_count }}</span>
            <span class="card-meta">📦 {{ formatSize(item.file_size) }}</span>
            <span class="card-meta">🕐 {{ item.created_at?.slice(0, 10) }}</span>
          </div>
        </div>
      </div>

      <!-- 分页 -->
      <div v-if="total > size" class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          :page-size="size"
          :total="total"
          background
          layout="prev, pager, next"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.material-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.search-card {
  border-radius: 8px;
}

.search-card :deep(.el-card__body) {
  padding: 20px 24px;
}

.list-card {
  border-radius: 8px;
  min-height: 400px;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.material-card {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 160px;
}

.material-card:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.12);
  transform: translateY(-2px);
}

.card-title {
  font-size: 16px;
  color: #303133;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-desc {
  font-size: 13px;
  color: #909399;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
  font-size: 12px;
  color: #909399;
}

.card-meta {
  white-space: nowrap;
}

.pagination-wrap {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
