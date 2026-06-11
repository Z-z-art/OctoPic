# 前端原理文档

## 1. 技术选型

| 项 | 选型 | 原因 |
|----|------|------|
| 框架 | Vue 3 Composition API | 更好的逻辑复用 |
| 构建 | Vite | 极快的冷启动和 HMR |
| UI 库 | Element Plus | 成熟的 Vue 3 组件库 |
| HTTP | Axios | 拦截器支持，统一错误处理 |
| 路由 | Vue Router 4 | 官方路由方案 |
| 状态管理 | Pinia | Vue 3 官方推荐，Composition API 风格 |
| 打包下载 | JSZip + FileSaver | 纯前端 ZIP 生成，无需后端参与 |

## 2. 路由设计

| 路径 | 组件 | 说明 |
|------|------|------|
| / | Home.vue | 首页：拖拽上传、文件校验、上传进度 |
| /result/:taskId | Result.vue | 结果页：轮询、画廊展示、下载 |

Logo 图片 (`/public/logo.png`) 在 App.vue 全局 header 中展示，点击可返回首页。

## 3. 状态管理（Pinia）

使用 `useTaskStore` 管理任务生命周期：

```
Store 状态:
  taskId, status, fileName, fileType, fileSize,
  imageCount, errorMsg, createdAt, images[], polling

Store 方法:
  fetchTask(id)        → 调用 GET /api/task/{id}，更新状态
  startPolling(id)     → 立即 fetch + 每 2s 轮询直到 completed/failed
  stopPolling()        → 清除 setInterval
  reset()              → 组件卸载时清理
```

## 4. 轮询策略

### 4.1 流程

```
Result 页 onMounted
  → store.startPolling(taskId)
  → fetchTask() 立即发起第一次查询
  → setInterval(fetchTask, 2000)
  → 每次 fetch 后检查 status:
      completed/failed → stopPolling()
      pending/processing → 继续轮询
```

### 4.2 边界情况

- 组件 `onUnmounted` 时调用 `store.reset()` 清除定时器
- `pollingTimer` 存储在闭包中，不暴露给模板
- 轮询期间页面展示 `el-skeleton` 骨架屏 + 加载图标
- 2s 间隔与后端异步处理的响应时间匹配，避免过度请求

## 5. 打包下载逻辑（JSZip + FileSaver）

```
用户点击"打包下载全部"
  → 创建 JSZip 实例
  → 创建子文件夹 "{原文件名}_images"
  → 遍历 images[] 数组:
      fetch 每张图片的 URL → response.blob()
      → folder.file(img.file_name, blob)
  → zip.generateAsync({ type: "blob" })
  → saveAs(blob, "{原文件名}_images.zip")
```

- 所有操作在前端完成，后端无需提供打包接口
- 大文件场景（图片总大小 > 100MB）可能受浏览器内存限制，后续可改为后端打包
- 单张下载通过 fetch + 动态创建 `<a>` 元素触发下载

## 6. 组件状态覆盖

### Home.vue — 三种状态

| 状态 | 展示 |
|------|------|
| 初始 | 拖拽上传区域 |
| 上传中 | el-progress 进度条 + "正在上传文件..." |
| 校验失败 | ElMessage.error 提示 |

### Result.vue — 四种状态

| 状态 | 展示 |
|------|------|
| processing/pending | el-skeleton 骨架屏 + 旋转加载图标 |
| failed | el-result error + 错误原因 |
| completed (有图) | 画廊网格 + 单张下载 + 打包下载按钮 |
| completed (无图) | el-empty "文档中没有图片" |
| 无效任务 | el-empty "无效的任务" |

## 7. 文件上传校验（前端）

- **扩展名**：`beforeUpload` 中检查文件后缀，仅允许 `.pdf` / `.docx`
- **大小**：`beforeUpload` 中检查 `file.size <= 50MB`
- **后端二次校验**：即使前端绕过，后端 API 也会返回 400

## 8. 跨域处理

开发环境通过 Vite `server.proxy` 将 `/api` 请求代理到 `http://localhost:8000`：
- 前端请求 `/api/upload` → Vite 代理 → `http://localhost:8000/api/upload`
- 无需 CORS 配置，生产环境通过 Nginx 反向代理统一处理
