# 后端原理文档

## 1. 架构概览

后端采用 FastAPI 框架，分层如下：

```
Router 层 (api/)
  ↓
Services 层 (services/)     ← 文档解析服务（PDF/DOCX）
  ↓
Tasks 层 (tasks/)            ← 后台异步任务编排
  ↓
Model 层 (models/)
  ↓
Database (SQLAlchemy + MySQL)
```

## 2. 核心数据流

### 2.1 上传→提取流程

```
Client                    Backend                         Storage
  │                          │                               │
  │  POST /api/upload        │                               │
  │  (multipart file)        │                               │
  │ ──────────────────────→ │                               │
  │                          │  校验扩展名 & 文件大小         │
  │                          │  保存到 ./uploads/temp/{uuid}.ext
  │                          │  INSERT tasks (status=pending) │
  │                          │  BackgroundTasks.add_task()   │
  │                          │                               │
  │  返回 { task_id }       │                               │
  │ ←────────────────────── │                               │
  │                          │  ┌─ 后台线程 ─────────────┐   │
  │                          │  │ status → processing     │   │
  │                          │  │ 调用 pdf/docx extractor │   │
  │                          │  │ 保存图片到 images/{uuid}/│   │
  │                          │  │ INSERT images            │   │
  │                          │  │ status → completed/failed│   │
  │                          │  └────────────────────────┘   │
  │                          │                               │
  │  GET /api/task/{uuid}    │                               │
  │ ──────────────────────→ │                               │
  │                          │  SELECT tasks WHERE uuid=     │
  │  返回 { status, images } │                               │
  │ ←────────────────────── │                               │
```

### 2.2 异步处理策略

采用 FastAPI `BackgroundTasks` 作为初期方案：

- 上传接口在返回响应前调用 `background_tasks.add_task(process_extraction, task_uuid)`
- FastAPI 在响应发送后将同步函数提交到内置线程池执行，不阻塞事件循环
- `process_extraction` 独立创建数据库会话（`SessionLocal()`），不依赖请求级 `get_db` 依赖

后续可从环境变量切换为 Redis Queue / Celery。

### 2.3 任务状态机

```
pending ──→ processing ──→ completed
  │                           │
  └───────────→ failed ←─────┘
```

- `pending`：任务已创建，等待后台处理
- `processing`：后台任务正在提取图片
- `completed`：提取成功，images 表中已有记录
- `failed`：提取失败，error_msg 记录原因

## 3. 错误处理策略

### 3.1 上传阶段（同步校验，立即返回 400）

| 错误 | HTTP 状态码 | 说明 |
|------|------------|------|
| 文件扩展名不在白名单 | 400 | 仅支持 .pdf 和 .docx |
| 文件大小超限 | 400 | 默认 50MB |
| 文件名为空 | 400 | 未选择文件 |

### 3.2 处理阶段（异步，记录到 tasks.error_msg）

| 场景 | tasks.status | error_msg |
|------|-------------|------------|
| 不支持的文件类型 | failed | "不支持的文件类型" |
| 文档加密或损坏 | failed | "文档解析失败: ..." |
| 文档无图片 | completed | NULL（image_count=0） |
| 临时文件丢失 | failed | "上传文件已丢失" |

### 3.3 统一响应格式

- 上传成功：`{"task_id": "xxx"}`
- 查询成功：`TaskDetailResponse` JSON
- 错误：HTTPException with detail

## 4. 文件存储策略

目录结构：

```
backend/uploads/
├── temp/                        # 上传临时文件
│   └── {uuid}.pdf               # 处理完成后自动删除
└── images/                      # 提取的图片（持久化）
    └── {uuid}/
        ├── 001.png
        ├── 002.jpg
        └── ...
```

- 图片通过 `/api/images/{task_id}/{file_name}` 静态文件挂载直接访问
- images 表的 `storage_path` 记录相对路径：`images/{task_uuid}/{file_name}`
- 后续切到 S3/OSS 时只需修改 services 和 StaticFiles 挂载，业务流程不变

## 5. 配置管理

使用 Pydantic Settings 管理配置，从环境变量或 `.env` 文件加载：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| DATABASE_URL | MySQL 连接串 | mysql+pymysql://root:@localhost:3306/octopic |
| UPLOAD_DIR | 文件存储根目录 | ./uploads |
| MAX_FILE_SIZE_MB | 文件大小上限 | 50 |
| ALLOWED_EXTENSIONS | 允许上传的扩展名 | .pdf,.docx |
| CORS_ORIGINS | 允许的跨域来源 | http://localhost:5173 |
