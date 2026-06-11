import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.task import Task, Image
from app.schemas.task import TaskDetailResponse, ImageItem
from app.tasks.extraction import process_extraction

router = APIRouter(prefix="/api", tags=["upload"])

ALLOWED_EXTENSIONS = {ext.strip().lower() for ext in settings.allowed_extensions.split(",")}


@router.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 校验文件扩展名
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名为空")
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="不支持的文件类型，仅支持 .pdf 和 .docx")

    # 读取文件内容并校验大小
    contents = await file.read()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(status_code=400, detail=f"文件大小超过 {settings.max_file_size_mb}MB 限制")

    # 保存到临时目录
    task_uuid = str(uuid.uuid4())
    temp_dir = Path(settings.upload_dir) / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / f"{task_uuid}{ext}"
    temp_path.write_bytes(contents)

    # 创建任务记录
    task = Task(
        uuid=task_uuid,
        file_name=file.filename,
        file_size=len(contents),
        file_type=ext.lstrip("."),
    )
    db.add(task)
    db.commit()

    # 触发后台处理
    background_tasks.add_task(process_extraction, task_uuid)

    return {"task_id": task_uuid}


@router.get("/task/{task_id}", response_model=TaskDetailResponse)
async def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.uuid == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    images = []
    if task.status == "completed":
        image_records = (
            db.query(Image)
            .filter(Image.task_id == task.id)
            .order_by(Image.order_index)
            .all()
        )
        images = [
            ImageItem(
                id=img.id,
                order_index=img.order_index,
                file_name=img.file_name,
                file_type=img.file_type,
                file_size=img.file_size,
                width=img.width,
                height=img.height,
                url=f"/api/images/{task_id}/{img.file_name}",
            )
            for img in image_records
        ]

    return TaskDetailResponse(
        task_id=task.uuid,
        status=task.status,
        file_name=task.file_name,
        file_type=task.file_type,
        file_size=task.file_size,
        image_count=task.image_count,
        error_msg=task.error_msg,
        created_at=task.created_at.isoformat(),
        images=images,
    )
