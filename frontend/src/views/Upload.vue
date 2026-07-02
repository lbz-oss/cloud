<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { uploadMaterial } from '@/api/materials'
import { ElMessage } from 'element-plus'
import type { UploadFile, UploadInstance } from 'element-plus'

const router = useRouter()

const formRef = ref()
const uploadRef = ref<UploadInstance>()
const loading = ref(false)
const fileList = ref<UploadFile[]>([])

const form = reactive({
  title: '',
  description: '',
})

const rules = {
  title: [{ required: true, message: '请输入资料标题', trigger: 'blur' }],
}

const beforeUpload = (file: File) => {
  const maxSize = 100 * 1024 * 1024 // 100MB
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过 100MB')
    return false
  }
  return true
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  const file = fileList.value[0].raw
  if (!file) {
    ElMessage.warning('请重新选择文件')
    return
  }

  loading.value = true
  try {
    await uploadMaterial(form.title, form.description || '', file)
    ElMessage.success('上传成功')
    router.push('/')
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="upload-page">
    <el-card shadow="never" class="upload-card">
      <h2 class="upload-title">上传资料</h2>
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
        size="large"
      >
        <el-form-item label="资料标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入资料标题" maxlength="200" show-word-limit />
        </el-form-item>

        <el-form-item label="资料描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="4"
            placeholder="请输入资料描述（选填）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="选择文件">
          <el-upload
            ref="uploadRef"
            v-model:file-list="fileList"
            :limit="1"
            :auto-upload="false"
            :before-upload="beforeUpload"
            drag
            accept="*"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">支持任意格式文件，单个文件不超过 100MB</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSubmit">
            提交上传
          </el-button>
          <el-button @click="router.push('/')">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.upload-page {
  max-width: 700px;
  margin: 0 auto;
}

.upload-card {
  border-radius: 8px;
}

.upload-title {
  font-size: 20px;
  color: #303133;
  margin-bottom: 24px;
}
</style>
