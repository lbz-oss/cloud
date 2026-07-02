<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/api/http'

interface UserItem {
  id: number
  username: string
  email: string | null
  role: string
  created_at: string
}

interface MaterialItem {
  id: number
  title: string
  uploader_name: string | null
  download_count: number
  created_at: string
}

const activeTab = ref('users')
const users = ref<UserItem[]>([])
const materials = ref<MaterialItem[]>([])
const loading = ref(false)

async function fetchUsers() {
  loading.value = true
  try {
    const res = await http.get('/users')
    users.value = res.data
  } finally {
    loading.value = false
  }
}

async function fetchMaterials() {
  loading.value = true
  try {
    const res = await http.get('/materials', { params: { size: 1000 } })
    materials.value = res.data.items
  } finally {
    loading.value = false
  }
}

async function handleDeleteUser(user: UserItem) {
  if (user.role === 'admin') {
    ElMessage.warning('不能删除管理员')
    return
  }
  try {
    await ElMessageBox.confirm(`确定要删除用户「${user.username}」吗？`, '确认删除', {
      type: 'warning',
    })
    await http.delete(`/users/${user.id}`)
    ElMessage.success('已删除')
    await fetchUsers()
  } catch { /* 用户取消 */ }
}

async function handleDeleteMaterial(mat: MaterialItem) {
  try {
    await ElMessageBox.confirm(`确定要删除资料「${mat.title}」吗？`, '确认删除', {
      type: 'warning',
    })
    await http.delete(`/materials/${mat.id}`)
    ElMessage.success('已删除')
    await fetchMaterials()
  } catch { /* 用户取消 */ }
}

onMounted(() => {
  fetchUsers()
  fetchMaterials()
})
</script>

<template>
  <div class="admin-page">
    <h2 class="page-title">⚙️ 管理后台</h2>

    <el-card shadow="never" class="admin-card">
      <el-tabs v-model="activeTab">
        <!-- 用户管理 -->
        <el-tab-pane label="用户管理" name="users">
          <el-table :data="users" v-loading="loading" stripe border>
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="role" label="角色" width="80">
              <template #default="{ row }">
                <el-tag :type="row.role === 'admin' ? 'danger' : 'primary'" size="small">
                  {{ row.role === 'admin' ? '管理员' : '学生' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="注册时间" width="180" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button
                  v-if="row.role !== 'admin'"
                  text
                  type="danger"
                  size="small"
                  @click="handleDeleteUser(row)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 资料管理 -->
        <el-tab-pane label="资料管理" name="materials">
          <el-table :data="materials" v-loading="loading" stripe border>
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="title" label="标题" />
            <el-table-column prop="uploader_name" label="上传者" width="120" />
            <el-table-column prop="download_count" label="下载次数" width="100" />
            <el-table-column prop="created_at" label="上传时间" width="180" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button
                  text
                  type="danger"
                  size="small"
                  @click="handleDeleteMaterial(row)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<style scoped>
.admin-page {
  max-width: 1100px;
  margin: 0 auto;
}

.page-title {
  font-size: 22px;
  margin-bottom: 16px;
  color: #303133;
}

.admin-card {
  border-radius: 8px;
}
</style>
