from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.models.task import Task, Image
from app.services.pdf_extractor import extract_images_from_pdf
from app.services.docx_extractor import extract_images_from_docx


def process_extraction(task_uuid: str):
    """
    后台任务：从文档中提取图片。
    1. 更新任务状态为 processing
    2. 调用对应的提取服务
    3. 保存图片文件并写入数据库
    4. 更新任务状态为 completed 或 failed
    """
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.uuid == task_uuid).first()
        if not task:
            return

        task.status = "processing"
        db.commit()

        file_ext = Path(task.file_name).suffix.lower()
        temp_dir = Path(settings.upload_dir) / "temp"
        temp_file = temp_dir / f"{task_uuid}{file_ext}"

        if not temp_file.exists():
            _fail_task(db, task, "上传文件已丢失")
            return

        # 调用提取服务
        if file_ext == ".pdf":
            img_list = extract_images_from_pdf(str(temp_file), str(temp_dir))
        elif file_ext == ".docx":
            img_list = extract_images_from_docx(str(temp_file), str(temp_dir))
        else:
            _fail_task(db, task, "不支持的文件类型")
            return

        # 保存图片并写入数据库
        images_dir = Path(settings.upload_dir) / "images" / task_uuid
        images_dir.mkdir(parents=True, exist_ok=True)

        for idx, img in enumerate(img_list, start=1):
            img_path = images_dir / img["file_name"]
            img_path.write_bytes(img["data"])

            image_record = Image(
                task_id=task.id,
                order_index=idx,
                file_name=img["file_name"],
                file_type=img["ext"],
                file_size=len(img["data"]),
                width=img.get("width"),
                height=img.get("height"),
                storage_path=f"images/{task_uuid}/{img['file_name']}",
            )
            db.add(image_record)

        task.status = "completed"
        task.image_count = len(img_list)
        db.commit()

        # 清理临时文件
        temp_file.unlink(missing_ok=True)

    except Exception as e:
        db.rollback()
        task = db.query(Task).filter(Task.uuid == task_uuid).first()
        if task:
            _fail_task(db, task, f"文档解析失败: {str(e)}")
    finally:
        db.close()


def _fail_task(db: Session, task: Task, message: str):
    task.status = "failed"
    task.error_msg = message
    db.commit()
