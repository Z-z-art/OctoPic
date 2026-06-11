# 后端实现文档

## 文件结构

```
backend/app/
├── main.py                    # FastAPI 应用入口
├── config.py                  # 配置管理
├── database.py                # 数据库引擎 & 会话
├── api/
│   └── upload.py              # 上传 & 查询接口
├── models/
│   └── task.py                # Task & Image ORM 模型
├── schemas/
│   └── task.py                # Pydantic 响应模型
├── services/
│   ├── pdf_extractor.py       # PDF 图片提取（含 EMF→PNG 转换）
│   ├── docx_extractor.py      # DOCX 图片提取（含 EMF→PNG 转换）
│   └── image_utils.py         # 图片格式工具（归一化、格式检测）
└── tasks/
    └── extraction.py          # 后台提取任务编排
```

## 函数清单

### backend/app/config.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 4 | `class Settings` | Pydantic Settings 配置类，读取 .env |

### backend/app/database.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 6 | `engine` | SQLAlchemy 引擎 |
| 7 | `SessionLocal` | 会话工厂 |
| 10 | `class Base` | ORM 基类 |
| 14 | `get_db()` | FastAPI 依赖注入，获取请求级数据库会话 |

### backend/app/main.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 13 | `app` | FastAPI 实例创建 |
| 16 | `@app.on_event("startup")` → `on_startup()` | 启动时自动建表（开发环境） |
| 21 | `app.add_middleware` | CORS 中间件 |
| 30 | `app.include_router(health.router)` | 注册健康检查路由 |
| 31 | `app.include_router(upload_router)` | 注册上传/查询路由 |
| 36 | `app.mount("/api/images", ...)` | 挂载图片静态文件目录 |

### backend/app/routers/health.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 3 | `router` | APIRouter，prefix="/api"，tags=["health"] |
| 6 | `ping()` | GET /api/ping 健康检查 |

### backend/app/models/task.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 8 | `class Task` | 任务表 ORM 模型，含 `pending/processing/completed/failed` 四种状态 |
| 32 | `class Image` | 图片表 ORM 模型 |

### backend/app/schemas/task.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 4 | `class TaskResponse` | 任务基础响应模型 |
| 16 | `class ImageItem` | 图片项响应模型 |
| 30 | `class TaskDetailResponse` | 任务详情响应模型（含图片列表） |

### backend/app/api/upload.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 13 | `router` | APIRouter，prefix="/api" |
| 15 | `ALLOWED_EXTENSIONS` | 从配置加载允许的扩展名集合 |
| 18 | `upload_file()` | POST /api/upload — 文件上传入口，校验→保存→创建任务→触发后台处理 |
| 60 | `get_task()` | GET /api/task/{task_id} — 查询任务状态和图片列表 |

### backend/app/tasks/extraction.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 11 | `process_extraction(task_uuid)` | 后台图片提取主流程：pending→processing→completed/failed |
| 83 | `_fail_task(db, task, message)` | 标记任务失败并写入错误原因 |

### backend/app/services/pdf_extractor.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 7 | `extract_images_from_pdf(file_path, output_dir)` | 使用 PyMuPDF(fitz) 遍历每页提取图片，自动将 EMF/WMF 转为 PNG，返回图片数据列表 |
| 51 | `_get_image_dimensions(img_bytes)` | 通过 Pillow 获取图片宽高，失败返回 (None, None) |

### backend/app/services/docx_extractor.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 7 | `extract_images_from_docx(file_path, output_dir)` | 遍历 DOCX rels 提取内嵌图片，自动将 EMF/WMF 转为 PNG，返回图片数据列表 |
| 48 | `_get_image_dimensions(img_bytes)` | 通过 Pillow 获取图片宽高，失败返回 (None, None) |

### backend/app/services/image_utils.py

| 行号 | 标识 | 说明 |
|------|------|------|
| 5 | `WEB_COMPATIBLE` | 浏览器原生支持的图片格式集合 |
| 8 | `is_web_compatible(ext)` | 判断扩展名是否可被浏览器渲染 |
| 12 | `normalize_image(img_bytes, ext)` | 将非 Web 兼容格式（EMF/WMF）转为 PNG；支持则为直通。返回 (bytes, ext, converted_bool) |

## 接口清单

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/ping` | 健康检查 |
| POST | `/api/upload` | 上传文档（multipart），返回 `{"task_id": "uuid"}` |
| GET | `/api/task/{task_id}` | 查询任务状态和图片列表 |
| GET | `/api/images/{task_id}/{file_name}` | 访问提取的图片（StaticFiles） |

## 踩坑记录

> 待补充。
