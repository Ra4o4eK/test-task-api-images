from aiohttp import web
import logging

from db import Database
from config import settings
from middleware import logging_middleware, auth_middleware_factory
from logging_config import setup_logging

from routes import handle_upload, handle_get_image, handle_get_logs


def create_app() -> web.Application:
    dsn = settings.db_path
    api_token = settings.API_TOKEN
    log_dir = settings.LOG_DIR
    log_level = settings.LOG_LEVEL

    setup_logging(log_dir, log_level)

    app = web.Application(middlewares=[
        logging_middleware,
        auth_middleware_factory(api_token),
    ])

    app["log_dir"] = log_dir
    db = Database(dsn)
    app["db"] = db

    async def on_startup(app: web.Application):
        await db.start()
        logging.getLogger(__name__).info("Application started and DB pool initialized")

    async def on_cleanup(app: web.Application):
        await db.stop()
        logging.getLogger(__name__).info("Application shutdown complete")

    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)

    app.add_routes([
        web.post("/upload", handle_upload),
        web.get("/images/{id}", handle_get_image),
        web.get("/logs", handle_get_logs),
    ])

    return app


if __name__ == "__main__":
    host = settings.HOST
    port = settings.PORT
    web.run_app(create_app(), host=host, port=port)
