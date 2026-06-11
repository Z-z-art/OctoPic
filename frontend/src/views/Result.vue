<template>
  <div class="result-page">
    <!-- 处理中 -->
    <div v-if="store.polling || store.status === 'pending'" class="processing">
      <el-skeleton :rows="3" animated />
      <div class="processing-text">
        <el-icon class="is-loading" :size="24"><Loading /></el-icon>
        <span>文档处理中，请稍候...</span>
        <p class="file-hint">文件：{{ store.fileName || taskId }}</p>
      </div>
    </div>

    <!-- 失败 -->
    <div v-else-if="store.status === 'failed'" class="error-box">
      <el-result
        icon="error"
        title="处理失败"
        :sub-title="store.errorMsg || '未知错误'"
      >
        <template #extra>
          <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
        </template>
      </el-result>
    </div>

    <!-- 完成 -->
    <div v-else-if="store.status === 'completed'" class="result-content">
      <div class="result-header">
        <h2>提取结果</h2>
        <p class="file-info">
          {{ store.fileName }} · {{ store.imageCount }} 张图片 ·
          {{ formatSize(store.fileSize) }}
        </p>
        <el-space>
          <el-button type="primary" :icon="Download" @click="downloadAllZip">
            打包下载全部 (ZIP)
          </el-button>
          <el-button @click="$router.push('/')">继续上传</el-button>
        </el-space>
      </div>

      <div v-if="store.images.length === 0" class="empty-images">
        <el-empty description="文档中没有图片" />
      </div>

      <div v-else class="gallery">
        <el-card
          v-for="img in store.images"
          :key="img.id"
          class="image-card"
          shadow="hover"
        >
          <!-- 非 Web 兼容格式：显示占位图 + 下载链接 -->
          <div v-if="!isWebCompatible(img.file_type)" class="unsupported-image">
            <div class="unsupported-icon">
              <el-icon :size="40"><WarningFilled /></el-icon>
            </div>
            <p class="unsupported-text">不支持预览</p>
            <p class="unsupported-format">{{ img.file_type.toUpperCase() }} 格式</p>
          </div>
          <!-- 正常图片 -->
          <el-image
            v-else
            :src="img.url"
            :preview-src-list="[img.url]"
            fit="contain"
            class="gallery-image"
            lazy
          >
            <template #error>
              <div class="image-error">
                <el-icon :size="32"><PictureFilled /></el-icon>
                <span>加载失败</span>
              </div>
            </template>
          </el-image>
          <div class="image-meta">
            <span class="img-name">{{ img.file_name }}</span>
            <span class="img-size">{{ formatSize(img.file_size) }}</span>
            <span v-if="img.width" class="img-dim">
              {{ img.width }} × {{ img.height }}
            </span>
          </div>
          <el-button
            type="primary"
            :icon="Download"
            size="small"
            plain
            class="download-btn"
            @click="downloadSingle(img)"
          >
            下载
          </el-button>
        </el-card>
      </div>
    </div>

    <!-- 初始状态（直接访问 /result） -->
    <div v-else class="empty-state">
      <el-empty description="无效的任务">
        <template #extra>
          <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
        </template>
      </el-empty>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { Download, Loading, WarningFilled, PictureFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import JSZip from 'jszip'
import { saveAs } from 'file-saver'
import { useTaskStore } from '../stores/task'
import { getImageUrl } from '../api'

const props = defineProps({ taskId: String })
const route = useRoute()
const store = useTaskStore()

onMounted(() => {
  const id = props.taskId || route.params.taskId
  if (id) {
    store.startPolling(id)
  }
})

onUnmounted(() => {
  store.reset()
})

function formatSize(bytes) {
  if (!bytes) return '0 B'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const WEB_COMPATIBLE = new Set(['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg', 'bmp'])
function isWebCompatible(ext) {
  if (!ext) return false
  return WEB_COMPATIBLE.has(ext.toLowerCase())
}

async function downloadSingle(img) {
  try {
    const url = getImageUrl(store.taskId, img.file_name)
    const resp = await fetch(url)
    const blob = await resp.blob()
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = img.file_name
    a.click()
    URL.revokeObjectURL(a.href)
  } catch {
    ElMessage.error('下载失败')
  }
}

async function downloadAllZip() {
  if (store.images.length === 0) return
  try {
    ElMessage.info('正在打包，请稍候...')
    const zip = new JSZip()
    const folder = zip.folder(store.fileName.replace(/\.[^.]+$/, '') + '_images')
    for (const img of store.images) {
      const url = getImageUrl(store.taskId, img.file_name)
      const resp = await fetch(url)
      const blob = await resp.blob()
      folder.file(img.file_name, blob)
    }
    const content = await zip.generateAsync({ type: 'blob' })
    saveAs(content, store.fileName.replace(/\.[^.]+$/, '') + '_images.zip')
    ElMessage.success('下载完成')
  } catch {
    ElMessage.error('打包下载失败')
  }
}
</script>

<style scoped>
.result-page {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px 16px;
}
.processing {
  text-align: center;
  padding: 48px 0;
}
.processing-text {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: #606266;
  font-size: 16px;
}
.file-hint {
  margin: 0;
  color: #909399;
  font-size: 13px;
}
.error-box {
  padding: 24px 0;
}
.result-header {
  text-align: center;
  margin-bottom: 24px;
}
.result-header h2 {
  margin: 0 0 8px;
  font-size: 22px;
  color: #303133;
}
.file-info {
  margin: 0 0 16px;
  color: #909399;
  font-size: 14px;
}
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}
.image-card {
  border-radius: 8px;
}
.gallery-image {
  width: 100%;
  height: 180px;
  border-radius: 4px;
  cursor: pointer;
}
.image-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 10px 0 6px;
  font-size: 12px;
  color: #909399;
}
.img-name {
  font-weight: 500;
  color: #606266;
  word-break: break-all;
}
.download-btn {
  width: 100%;
}
.unsupported-image {
  width: 100%;
  height: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 4px;
  color: #909399;
}
.unsupported-icon {
  color: #c0c4cc;
  margin-bottom: 8px;
}
.unsupported-text {
  margin: 0;
  font-size: 14px;
  color: #909399;
}
.unsupported-format {
  margin: 4px 0 0;
  font-size: 12px;
  color: #c0c4cc;
}
.image-error {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  color: #c0c4cc;
  font-size: 13px;
  gap: 6px;
}
.empty-images, .empty-state {
  padding: 48px 0;
}
</style>
