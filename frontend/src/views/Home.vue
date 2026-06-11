<template>
  <div class="home">
    <div class="hero">
      <h2>轻松提取文档中的每一张图片</h2>
      <p>支持 PDF 和 Word 文档，拖拽上传，自动解析，一键下载</p>
    </div>

    <el-card class="upload-card">
      <el-upload
        ref="uploadRef"
        class="upload-area"
        drag
        action="/api/upload"
        :accept="'.pdf,.docx'"
        :limit="1"
        :before-upload="beforeUpload"
        :on-success="onUploadSuccess"
        :on-error="onUploadError"
        :on-progress="onUploadProgress"
        :show-file-list="false"
      >
        <el-icon class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-text">
          <p class="upload-title">将文件拖拽到此处，或<em>点击上传</em></p>
          <p class="upload-hint">仅支持 .pdf / .docx，文件大小不超过 50MB</p>
        </div>
      </el-upload>
    </el-card>

    <div v-if="uploading" class="progress-bar">
      <el-progress :percentage="progressPercent" :stroke-width="6" />
      <p class="progress-text">正在上传文件...</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const uploadRef = ref(null)
const uploading = ref(false)
const progressPercent = ref(0)

const MAX_SIZE = 50 * 1024 * 1024

function beforeUpload(file) {
  const ext = file.name.split('.').pop().toLowerCase()
  if (!['pdf', 'docx'].includes(ext)) {
    ElMessage.error('不支持的文件类型，仅支持 .pdf 和 .docx')
    return false
  }
  if (file.size > MAX_SIZE) {
    ElMessage.error('文件大小超过 50MB 限制')
    return false
  }
  uploading.value = true
  progressPercent.value = 0
  return true
}

function onUploadProgress(event) {
  progressPercent.value = Math.round((event.loaded / event.total) * 100)
}

function onUploadSuccess(response) {
  uploading.value = false
  if (response.task_id) {
    router.push({ name: 'Result', params: { taskId: response.task_id } })
  }
}

function onUploadError(err) {
  uploading.value = false
  const msg = err?.response?.data?.detail || '上传失败，请重试'
  ElMessage.error(msg)
}
</script>

<style scoped>
.home {
  max-width: 700px;
  margin: 0 auto;
  padding: 48px 16px;
}
.hero {
  text-align: center;
  margin-bottom: 32px;
}
.hero h2 {
  font-size: 24px;
  color: #303133;
  margin: 0 0 8px;
}
.hero p {
  color: #909399;
  margin: 0;
}
.upload-card {
  border-radius: 8px;
}
.upload-area {
  width: 100%;
}
:deep(.el-upload-dragger) {
  padding: 48px 24px;
  border-radius: 8px;
}
.upload-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 8px;
}
.upload-title {
  font-size: 16px;
  color: #303133;
  margin: 0;
}
.upload-title em {
  color: #409eff;
  font-style: normal;
}
.upload-hint {
  font-size: 13px;
  color: #c0c4cc;
  margin: 8px 0 0;
}
.progress-bar {
  margin-top: 24px;
  text-align: center;
}
.progress-text {
  margin: 8px 0 0;
  color: #909399;
  font-size: 13px;
}
</style>
