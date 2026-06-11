import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export function uploadFile(file, onProgress) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  })
}

export function getTask(taskId) {
  return api.get(`/task/${taskId}`)
}

export function getImageUrl(taskId, fileName) {
  return `/api/images/${taskId}/${fileName}`
}
