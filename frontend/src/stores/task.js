import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getTask } from '../api'

export const useTaskStore = defineStore('task', () => {
  const taskId = ref('')
  const status = ref('')        // pending | processing | completed | failed
  const fileName = ref('')
  const fileType = ref('')
  const fileSize = ref(0)
  const imageCount = ref(0)
  const errorMsg = ref('')
  const createdAt = ref('')
  const images = ref([])
  const polling = ref(false)

  let pollingTimer = null

  async function fetchTask(id) {
    try {
      const res = await getTask(id)
      const d = res.data
      taskId.value = d.task_id
      status.value = d.status
      fileName.value = d.file_name
      fileType.value = d.file_type
      fileSize.value = d.file_size
      imageCount.value = d.image_count
      errorMsg.value = d.error_msg || ''
      createdAt.value = d.created_at
      images.value = d.images || []
    } catch (e) {
      status.value = 'failed'
      errorMsg.value = '获取任务信息失败'
    }
  }

  function startPolling(id) {
    taskId.value = id
    status.value = 'processing'
    polling.value = true
    fetchTask(id)
    pollingTimer = setInterval(async () => {
      await fetchTask(id)
      if (status.value === 'completed' || status.value === 'failed') {
        stopPolling()
      }
    }, 2000)
  }

  function stopPolling() {
    polling.value = false
    if (pollingTimer) {
      clearInterval(pollingTimer)
      pollingTimer = null
    }
  }

  function reset() {
    stopPolling()
    taskId.value = ''
    status.value = ''
    fileName.value = ''
    images.value = []
    errorMsg.value = ''
  }

  return {
    taskId, status, fileName, fileType, fileSize,
    imageCount, errorMsg, createdAt, images, polling,
    fetchTask, startPolling, stopPolling, reset,
  }
})
