# OctoPic — 文档图片提取工具

## 项目根目录树
OctoPic 是一款在线文档图片提取工具。用户上传 PDF/Word 文件，后端自动提取所有图片，前端以画廊形式展示并提供单张或打包下载。

```
OctoPic/
├── Prompt.txt                          # 项目设计任务书
├── backend/                            # 后端 (FastAPI)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                     # 应用入口
│   │   ├── config.py                   # 配置管理 (Pydantic Settings)
│   │   ├── database.py                 # 数据库引擎 & Session
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── task.py                 # Task & Image 模型
│   │   └── routers/
│   │       ├── __init__.py
│   │       └── health.py               # GET /api/v1/ping
│   ├── storage/                        # 文件存储目录 (gitignored)
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/                           # 前端 (Vue 3 + Vite)
│   ├── src/
│   │   ├── App.vue                     # 根组件
│   │   ├── main.js                     # 入口
│   │   ├── router/
│   │   │   └── index.js                # 路由配置
│   │   └── views/
│   │       └── Home.vue                # 首页
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .gitignore
└── docs/                               # 文档体系
    ├── readme.md                       # 本文件
    ├── OVERVIEW.md                     # 项目总览 (架构/技术栈/目录树)
    ├── requirements/
    │   └── PRD.md                      # 产品需求文档
    ├── backend/
    │   ├── PRINCIPLE.md                # 后端原理
    │   └── IMPLEMENTATION.md           # 后端实现
    ├── frontend/
    │   ├── PRINCIPLE.md                # 前端原理
    │   └── IMPLEMENTATION.md           # 前端实现
    └── database/
        ├── PRINCIPLE.md                # 数据库设计原理 & DDL
        └── IMPLEMENTATION.md           # SQL 迁移脚本 (待填充)
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI (Python 3.10+) |
| ORM | SQLAlchemy 2.0 |
| 数据库 | MySQL 8.0 (InnoDB) |
| 任务队列 | 背景线程 (初期), 后续可切 Redis/Celery |
| 前端框架 | Vue 3 (Composition API) |
| 构建工具 | Vite 5 |
| UI 组件库 | Element Plus |
| HTTP 客户端 | Axios |

## 环境变量

### 后端 (backend/.env)

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | MySQL 连接串 | `mysql+pymysql://root:@localhost:3306/octopic` |
| `STORAGE_DIR` | 文件存储目录 | `./storage` |
| `MAX_FILE_SIZE_MB` | 上传文件大小上限 | `50` |
| `CORS_ORIGINS` | 允许跨域来源 (逗号分隔) | `http://localhost:5173` |

> 未来扩展：`REDIS_URL`（Celery 任务队列）、`OSS_ENDPOINT`（对象存储端点）

## 如何启动

### 1. 数据库

```sql
CREATE DATABASE octopic CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 后端

```bash
cd backend
cp .env.example .env          # 按需修改数据库连接信息
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

启动后访问 http://localhost:8000/api/v1/ping 验证健康检查。

### 3. 前端

```bash
cd frontend
npm install
npm run dev
```

启动后访问 http://localhost:5173，API 请求自动代理到 8000 端口。

## 文档体系

每个核心模块包含两份文档：
- **PRINCIPLE.md** — 设计原理，回答"为什么这样做"：架构决策、数据流、选型理由
- **IMPLEMENTATION.md** — 实现细节，记录"具体怎么做"：代码说明、踩坑记录、部署步骤

总览文档 (`docs/OVERVIEW.md`) 提供项目全局视图，建议先阅读。
