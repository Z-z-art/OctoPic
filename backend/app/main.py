from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.models.task import Task, Image  # noqa: F401  # 确保模型注册
from app.routers import health
from app.api.upload import router as upload_router

app = FastAPI(title="OctoPic API", version="0.1.0")


@app.on_event("startup")
def on_startup():
    """开发环境自动建表（生产环境请使用迁移脚本）"""
    Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router)
app.include_router(upload_router)

# 挂载图片静态目录
images_dir = Path(settings.upload_dir) / "images"
images_dir.mkdir(parents=True, exist_ok=True)
app.mount("/api/images", StaticFiles(directory=str(images_dir)), name="images")
