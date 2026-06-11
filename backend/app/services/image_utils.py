import io
from PIL import Image

# 浏览器 <img> 标签原生支持的格式
WEB_COMPATIBLE = {"png", "jpg", "jpeg", "gif", "webp", "svg", "bmp"}


def is_web_compatible(ext: str) -> bool:
    return ext.lower() in WEB_COMPATIBLE


def normalize_image(img_bytes: bytes, ext: str) -> tuple[bytes, str, bool]:
    """
    将非 Web 兼容格式（EMF/WMF 等）转换为 PNG。
    返回 (bytes, ext, converted)。
    converted 为 True 表示发生了转换。
    """
    ext_lower = ext.lower()
    if is_web_compatible(ext_lower):
        return img_bytes, ext, False

    try:
        img = Image.open(io.BytesIO(img_bytes))
        img = img.convert("RGB")
        output = io.BytesIO()
        img.save(output, format="PNG")
        return output.getvalue(), "png", True
    except Exception:
        return img_bytes, ext, False
