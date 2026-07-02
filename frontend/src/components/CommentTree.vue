<script setup lang="ts">
import type { CommentItem } from '@/api/comments'

const props = defineProps<{
  comments: CommentItem[]
  currentUserId?: number
  isAdmin?: boolean
}>()

const emit = defineEmits<{
  reply: [comment: CommentItem]
  delete: [commentId: number]
}>()

function canDelete(comment: CommentItem): boolean {
  return props.isAdmin || props.currentUserId === comment.user_id
}
</script>

<template>
  <div class="comment-tree">
    <div v-for="comment in comments" :key="comment.id" class="comment-node">
      <div class="comment-item">
        <div class="comment-avatar">👤</div>
        <div class="comment-body">
          <div class="comment-header">
            <span class="comment-user">{{ comment.username || '匿名' }}</span>
            <span class="comment-time">{{ comment.created_at?.slice(0, 16).replace('T', ' ') }}</span>
          </div>
          <div class="comment-content">{{ comment.content }}</div>
          <div class="comment-actions">
            <el-button text size="small" @click="emit('reply', comment)">回复</el-button>
            <el-button
              v-if="canDelete(comment)"
              text
              size="small"
              type="danger"
              @click="emit('delete', comment.id)"
            >
              删除
            </el-button>
          </div>
        </div>
      </div>

      <!-- 递归渲染子回复 -->
      <div v-if="comment.replies && comment.replies.length > 0" class="comment-replies">
        <CommentTree
          :comments="comment.replies"
          :current-user-id="currentUserId"
          :is-admin="isAdmin"
          @reply="emit('reply', $event)"
          @delete="emit('delete', $event)"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.comment-tree {
  padding: 0;
}

.comment-node {
  margin-bottom: 4px;
}

.comment-item {
  display: flex;
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.comment-avatar {
  font-size: 28px;
  flex-shrink: 0;
}

.comment-body {
  flex: 1;
  min-width: 0;
}

.comment-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.comment-user {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
}

.comment-time {
  font-size: 12px;
  color: #c0c4cc;
}

.comment-content {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  word-break: break-all;
}

.comment-actions {
  margin-top: 4px;
}

.comment-replies {
  margin-left: 44px;
  padding-left: 12px;
  border-left: 2px solid #e4e7ed;
}
</style>
