import logging
import os
from logging.handlers import RotatingFileHandler
from contextvars import ContextVar

# Context variable to keep current route per request
current_route: ContextVar[str] = ContextVar("current_route", default="-")

class RouteContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            record.route = current_route.get()
        except LookupError:
            record.route = "-"
        # Alias funcName to functionName in format
        if not hasattr(record, "functionName"):
            record.functionName = record.funcName
        return True

def setup_logging(log_dir: str, level: str = "INFO") -> None:
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "app.log")

    log_level = getattr(logging, level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s,%(msecs)d: %(route)s: %(functionName)s: %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = RotatingFileHandler(log_path, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(RouteContextFilter())

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(RouteContextFilter())

    root = logging.getLogger()
    root.setLevel(log_level)
    # Clear existing handlers to avoid duplication when reloading
    root.handlers = []
    root.addHandler(file_handler)
    root.addHandler(stream_handler)

    logging.getLogger("PIL").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)


def get_log_file_path(log_dir: str) -> str:
    return os.path.join(log_dir, "app.log")
