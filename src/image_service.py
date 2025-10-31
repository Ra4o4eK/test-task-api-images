import io
from typing import Optional, Tuple
from PIL import Image
import asyncio


SUPPORTED_INPUT_FORMATS = {"JPEG", "PNG", "BMP", "GIF", "TIFF", "WEBP"}


def _process_image_sync(
    data: bytes,
    target_width: Optional[int],
    target_height: Optional[int],
    quality: Optional[int]
) -> Tuple[bytes, int, int]:
    with Image.open(io.BytesIO(data)) as img:
        img.load()
        if img.mode in ("RGBA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        if target_width or target_height:
            src_w, src_h = img.size
            new_w = target_width or src_w
            new_h = target_height or src_h
            img = img.resize((int(new_w), int(new_h)), Image.LANCZOS)

        out = io.BytesIO()
        save_kwargs = {"format": "JPEG"}
        if quality is not None:
            q = max(1, min(95, int(quality)))
            save_kwargs.update({"quality": q, "optimize": True, "progressive": True})
        else:
            save_kwargs.update({"quality": 85, "optimize": True, "progressive": True})
        img.save(out, **save_kwargs)
        out_bytes = out.getvalue()
        width, height = img.size
        return out_bytes, width, height


async def process_image_to_jpeg(
    data: bytes,
    target_width: Optional[int] = None,
    target_height: Optional[int] = None,
    quality: Optional[int] = None,
) -> Tuple[bytes, int, int]:
    return await asyncio.to_thread(_process_image_sync, data, target_width, target_height, quality)
