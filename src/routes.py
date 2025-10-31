import os
import uuid
import logging
from aiohttp import web

from db import Database
from image_service import process_image_to_jpeg
from logging_config import get_log_file_path


async def handle_upload(request: web.Request) -> web.Response:
    logger = logging.getLogger("upload")

    if not request.content_type.startswith("multipart/"):
        raise web.HTTPBadRequest(text="Expected multipart/form-data")

    reader = await request.multipart()
    file_data = None
    params = {"quality": None, "x": None, "y": None}

    async for part in reader:
        if part.name == "file":
            file_data = await part.read(decode=False)
        elif part.name in ("quality", "x", "y"):
            text = (await part.text()).strip()
            try:
                params[part.name] = int(text)
            except ValueError:
                raise web.HTTPBadRequest(text=f"Invalid value for {part.name}: {text}")

    if not file_data:
        raise web.HTTPBadRequest(text="Empty body")

    quality = params["quality"]
    x = params["x"]
    y = params["y"]

    try:
        jpeg_bytes, width, height = await process_image_to_jpeg(file_data, x, y, quality)
    except Exception as e:
        logger.exception("Failed to process image")
        raise web.HTTPBadRequest(text=f"Invalid image or parameters: {e}")

    db: Database = request.app["db"]
    image_id = await db.save_image(jpeg_bytes, width, height, content_type="image/jpeg")

    logger.info(f"Image {image_id} saved ({width}x{height})")
    return web.json_response({
        "id": str(image_id),
        "width": width,
        "height": height,
        "content_type": "image/jpeg",
        "size_bytes": len(jpeg_bytes),
    })


async def handle_get_image(request: web.Request) -> web.Response:
    db: Database = request.app["db"]
    try:
        image_id = uuid.UUID(request.match_info["id"])
    except Exception:
        raise web.HTTPBadRequest(text="Invalid id")

    row = await db.get_image(image_id)
    if not row:
        raise web.HTTPNotFound(text="Not found")
    content, content_type, width, height = row
    return web.Response(body=content, content_type=content_type)


async def handle_get_logs(request: web.Request) -> web.Response:
    log_dir = request.app["log_dir"]
    log_path = get_log_file_path(log_dir)

    if not os.path.exists(log_path):
        return web.Response(text="", content_type="text/plain", charset="utf-8")

    try:
        max_bytes = 1024 * 1024
        size = os.path.getsize(log_path)

        with open(log_path, "rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
            data = f.read()

        text = data.decode("utf-8", errors="replace")

        return web.Response(
            text=text,
            content_type="text/plain",
            charset="utf-8"
        )
    except Exception as e:
        raise web.HTTPInternalServerError(text=str(e))
