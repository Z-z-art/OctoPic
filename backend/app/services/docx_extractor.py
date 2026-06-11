from docx import Document
from pathlib import Path

from app.services.image_utils import normalize_image


def extract_images_from_docx(file_path: str, output_dir: str) -> list[dict]:
    """
    从 DOCX 文件中提取所有内嵌图片。
    EMF/WMF 等非 Web 兼容格式会自动转换为 PNG。
    返回: [{"file_name": "001.png", "ext": "png", "data": bytes, "width": w, "height": h}, ...]
    """
    images = []
    doc = Document(file_path)
    img_index = 0

    for rel in doc.part.rels.values():
        if "image" not in str(rel.reltype):
            continue

        image_part = rel.target_part
        img_bytes = image_part.blob
        content_type = image_part.content_type  # e.g. "image/png", "image/x-emf"

        ext = content_type.split("/")[-1]
        if ext == "jpeg":
            ext = "jpg"

        # 将 EMF/WMF 等非 Web 格式转为 PNG
        img_bytes, ext, converted = normalize_image(img_bytes, ext)

        width, height = _get_image_dimensions(img_bytes)

        img_index += 1
        file_name = f"{img_index:03d}.{ext}"

        images.append({
            "file_name": file_name,
            "ext": ext,
            "data": img_bytes,
            "width": width,
            "height": height,
        })

    return images


def _get_image_dimensions(img_bytes: bytes) -> tuple[int | None, int | None]:
    """尝试获取图片尺寸，失败返回 (None, None)"""
    try:
        from PIL import Image
        import io
        with Image.open(io.BytesIO(img_bytes)) as img:
            return img.width, img.height
    except Exception:
        return None, None
