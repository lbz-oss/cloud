<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getMaterial, incrementDownload, deleteMaterial, type MaterialItem } from '@/api/materials'
import { listComments, createComment, deleteComment, type CommentItem } from '@/api/comments'
import { ElMessage, ElMessageBox } from 'element-plus'
import CommentTree from '@/components/CommentTree.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const material = ref<MaterialItem | null>(null)
const comments = ref<CommentItem[]>([])
const loading = ref(false)
const commentLoading = ref(false)

// 发表评论
const commentText = ref('')
const replyTo = ref<{ id: number; username: string } | null>(null)
const submitting = ref(false)

const materialId = Number(route.params.id)

async function fetchMaterial() {
  loading.value = true
  try {
    material.value = await getMaterial(materialId)
  } catch {
    ElMessage.error('资料不存在')
    router.push('/')
  } finally {
    loading.value = false
  }
}

async function fetchComments() {
  commentLoading.value = true
  try {
    comments.value = await listComments(materialId)
  } catch {
    comments.value = []
  } finally {
    commentLoading.value = false
  }
}

async function handleDownload() {
  if (!material.value) return
  window.open(material.value.file_url, '_blank')
  try {
    const res = await incrementDownload(materialId)
    material.value.download_count = res.download_count
  } catch { /* 非关键错误 */ }
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm('确定要删除这份资料吗？', '确认删除', {
      type: 'warning',
    })
    await deleteMaterial(materialId)
    ElMessage.success('已删除')
    router.push('/')
  } catch { /* 用户取消 */ }
}

async function handleSubmitComment() {
  if (!commentText.value.trim()) return
  submitting.value = true
  try {
    await createComment(
      commentText.value.trim(),
      materialId,
      replyTo.value?.id
    )
    commentText.value = ''
    replyTo.value = null
    ElMessage.success('评论发表成功')
    await fetchComments()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '发表失败')
  } finally {
    submitting.value = false
  }
}

async function handleDeleteComment(commentId: number) {
  try {
    await deleteComment(commentId)
    ElMessage.success('已删除')
    await fetchComments()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '删除失败')
  }
}

function replyToComment(c: CommentItem) {
  replyTo.value = { id: c.id, username: c.username || '匿名' }
}

function cancelReply() {
  replyTo.value = null
}

function formatSize(bytes: number | null): string {
  if (bytes == null) return '未知'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

const canDelete = () => {
  if (!auth.user || !material.value) return false
  return auth.user.id === material.value.uploader_id || auth.isAdmin
}

onMounted(() => {
  fetchMaterial()
  fetchComments()
})
</script>

<template>
  <div class="detail-page" v-loading="loading">
    <!-- 面包屑 -->
    <el-breadcrumb separator="/" style="margin-bottom: 16px;">
      <el-breadcrumb-item :to="{ path: '/' }">资料列表</el-breadcrumb-item>
      <el-breadcrumb-item>{{ material?.title || '详情' }}</el-breadcrumb-item>
    </el-breadcrumb>

    <template v-if="material">
      <!-- 资料信息 -->
      <el-card shadow="never" class="info-card">
        <h2 class="detail-title">{{ material.title }}</h2>
        <div class="detail-meta">
          <span>👤 {{ material.uploader_name || '未知' }}</span>
          <span>⬇ 下载 {{ material.download_count }} 次</span>
          <span>📦 {{ formatSize(material.file_size) }}</span>
          <span>🕐 {{ material.created_at?.slice(0, 10) }}</span>
        </div>
        <p class="detail-desc">{{ material.description || '暂无描述' }}</p>
        <div class="detail-actions">
          <el-button type="primary" size="large" @click="handleDownload">
            下载资料
          </el-button>
          <el-button
            v-if="canDelete()"
            type="danger"
            size="large"
            @click="handleDelete"
          >
            删除资料
          </el-button>
        </div>
      </el-card>

      <!-- 评论区域 -->
      <el-card shadow="never" class="comment-card">
        <h3 class="comment-header">评论 ({{ comments.length }})</h3>

        <!-- 发表评论 -->
        <div class="comment-input">
          <p v-if="replyTo" class="reply-tip">
            回复 @{{ replyTo.username }}
            <el-button text type="danger" size="small" @click="cancelReply">取消</el-button>
          </p>
          <el-input
            v-model="commentText"
            type="textarea"
            :rows="3"
            placeholder="写下你的评论..."
            maxlength="500"
            show-word-limit
          />
          <div class="comment-submit">
            <el-button
              type="primary"
              :loading="submitting"
              :disabled="!auth.isLoggedIn"
              @click="handleSubmitComment"
            >
              {{ auth.isLoggedIn ? '发表评论' : '请先登录' }}
            </el-button>
          </div>
        </div>

        <!-- 评论树 -->
        <div v-loading="commentLoading" class="comment-list">
          <template v-if="comments.length === 0 && !commentLoading">
            <el-empty description="暂无评论，来发表第一条吧" :image-size="80" />
          </template>
          <CommentTree
            v-else
            :comments="comments"
            :current-user-id="auth.user?.id"
            :is-admin="auth.isAdmin"
            @reply="replyToComment"
            @delete="handleDeleteComment"
          />
        </div>
      </el-card>
    </template>
  </div>
</template>

<style scoped>
.detail-page {
  max-width: 900px;
  margin: 0 auto;
}

.info-card {
  border-radius: 8px;
  margin-bottom: 16px;
}

.detail-title {
  font-size: 24px;
  color: #303133;
  margin-bottom: 12px;
}

.detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 13px;
  color: #909399;
  margin-bottom: 16px;
}

.detail-desc {
  color: #606266;
  line-height: 1.8;
  margin-bottom: 16px;
  white-space: pre-wrap;
}

.detail-actions {
  display: flex;
  gap: 12px;
}

.comment-card {
  border-radius: 8px;
}

.comment-header {
  margin-bottom: 16px;
  color: #303133;
}

.comment-input {
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.reply-tip {
  font-size: 13px;
  color: #409eff;
  margin-bottom: 6px;
}

.comment-submit {
  margin-top: 8px;
  text-align: right;
}

.comment-list {
  min-height: 100px;
}
</style>
