# 前端实现文档

## 文件结构

```
frontend/src/
├── App.vue                    # 根组件（Logo + header + router-view）
├── main.js                    # 入口：挂载 Pinia / ElementPlus / Router
├── api/
│   └── index.js               # Axios 实例 & 封装接口
├── stores/
│   └── task.js                # Pinia task store（状态 + 轮询）
├── router/
│   └── index.js               # Vue Router 配置
└── views/
    ├── Home.vue               # 首页：拖拽上传
    └── Result.vue             # 结果页：画廊 + 下载
```

## 组件 & 函数清单

### frontend/src/main.js

| 行号 | 标识 | 说明 |
|------|------|------|
| 1 | 入口 | createApp → Pinia → ElementPlus → Router → mount |

### frontend/src/App.vue

| 行号 | 标识 | 说明 |
|------|------|------|
| 1-16 | `<template>` | 全局布局：Logo + 品牌名"章鱼图析" + `<router-view>` |
| 18-19 | `<script setup>` | 无逻辑 |
| 21-58 | `<style>` | 全局样式、header 布局、logo 尺寸 |

### frontend/src/api/index.js

| 行号 | 标识 | 说明 |
|------|------|------|
| 3 | `api` | Axios 实例，baseURL="/api"，timeout=30s |
| 8 | `uploadFile(file, onProgress)` | POST /api/upload，支持 onUploadProgress |
| 17 | `getTask(taskId)` | GET /api/task/{taskId} |
| 21 | `getImageUrl(taskId, fileName)` | 返回图片静态文件路径 |

### frontend/src/router/index.js

| 行号 | 标识 | 说明 |
|------|------|------|
| 5-8 | `routes` | `/` → Home，`/result/:taskId` → Result (props: true) |

### frontend/src/stores/task.js

| 行号 | 标识 | 说明 |
|------|------|------|
| 5 | `useTaskStore` | Pinia store（Composition API 风格） |
| 6-15 | 状态 refs | taskId, status, fileName, fileType, fileSize, imageCount, errorMsg, createdAt, images, polling |
| 19 | `fetchTask(id)` | 调用 getTask API 并写入状态 |
| 38 | `startPolling(id)` | 立即 fetch + setInterval(2s) 轮询 |
| 51 | `stopPolling()` | clearInterval |
| 59 | `reset()` | 停止轮询 + 清空所有状态 |

### frontend/src/views/Home.vue

| 行号 | 标识 | 说明 |
|------|------|------|
| 1-35 | `<template>` | hero 文案 + el-upload 拖拽区 + 进度条 |
| 37-81 | `<script setup>` | |
| 43 | `router` | useRouter 实例 |
| 44 | `uploadRef` | el-upload 组件引用 |
| 45 | `uploading` | 上传中标记 |
| 46 | `progressPercent` | 上传进度百分比 |
| 48 | `MAX_SIZE` | 50MB 常量 |
| 50 | `beforeUpload(file)` | 前端校验：扩展名 + 大小 |
| 65 | `onUploadProgress(event)` | 更新进度百分比 |
| 69 | `onUploadSuccess(response)` | 获取 task_id → 跳转 /result/:taskId |
| 76 | `onUploadError(err)` | 显示错误提示 |

### frontend/src/views/Result.vue

| 行号 | 标识 | 说明 |
|------|------|------|
| 1-107 | `<template>` | 四种状态：处理中 / 失败 / 完成 / 无效任务；非 Web 兼容格式显示占位图 |
| 109-181 | `<script setup>` | |
| 119 | `props` | 接收 taskId prop |
| 120 | `route` | useRoute 实例 |
| 121 | `store` | useTaskStore 实例 |
| 123 | `onMounted` | 从 props 或 route.params 获取 taskId → startPolling |
| 130 | `onUnmounted` | 调用 store.reset() 清理 |
| 134 | `formatSize(bytes)` | 文件大小格式化（B → KB → MB） |
| 141 | `WEB_COMPATIBLE` | 浏览器原生支持的图片格式集合 |
| 142 | `isWebCompatible(ext)` | 检测图片格式是否可被浏览器渲染（png/jpg/gif/webp/svg/bmp） |
| 147 | `downloadSingle(img)` | fetch 图片 → Blob → 动态创建 `<a>` 触发下载 |
| 162 | `downloadAllZip()` | JSZip 打包全部图片 → FileSaver 下载 ZIP |
