import fitz  # PyMuPDF
from pathlib import Path

from app.services.image_utils import normalize_image


def extract_images_from_pdf(file_path: str, output_dir: str) -> list[dict]:
    """
    从 PDF 文件中提取所有图片。
    EMF/WMF 等非 Web 兼容格式会自动转换为 PNG。
    返回: [{"file_name": "001.png", "ext": "png", "data": bytes, "width": w, "height": h}, ...]
    """
    images = []
    doc = fitz.open(file_path)
    img_index = 0

    for page_num in range(len(doc)):
        page = doc[page_num]
        image_list = page.get_images(full=True)

        for img_info in image_list:
            xref = img_info[0]
            base_image = doc.extract_image(xref)
            img_bytes = base_image["image"]
            raw_ext = base_image["ext"]
            width = base_image["width"]
            height = base_image["height"]

            # 将 EMF/WMF 等非 Web 格式转为 PNG
            img_bytes, ext, _ = normalize_image(img_bytes, raw_ext)

            img_index += 1
            file_name = f"{img_index:03d}.{ext}"

            # 如果发生了格式转换，重新获取尺寸
            if ext != raw_ext:
                width, height = _get_image_dimensions(img_bytes)

            images.append({
                "file_name": file_name,
                "ext": ext,
                "data": img_bytes,
                "width": width,
                "height": height,
            })

    doc.close()
    return images


def _get_image_dimensions(img_bytes: bytes) -> tuple[int | None, int | None]:
    try:
        from PIL import Image
        import io
        with Image.open(io.BytesIO(img_bytes)) as img:
            return img.width, img.height
    except Exception:
        return None, None
