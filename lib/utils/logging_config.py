from __future__ import annotations

import contextvars
import io
import logging
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


DEFAULT_LOG_DIR = Path("reports") / "logs"
DEFAULT_LOG_FILE = "framework.log"
DEFAULT_LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] [%(test_nodeid)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_FRAMEWORK_HANDLER_ATTR = "_trackify_framework_handler"
_TEST_NODEID = contextvars.ContextVar("trackify_test_nodeid", default="-")


class TestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.test_nodeid = _TEST_NODEID.get()
        return True


@dataclass
class TestLogCapture:
    nodeid: str
    handler: logging.Handler
    stream: io.StringIO
    token: contextvars.Token


def setup_framework_logging(root_dir: Path | str | None = None) -> Path:
    """Configure framework logging and return the main log file path."""
    root_path = Path(root_dir).resolve() if root_dir is not None else Path.cwd()
    log_dir = _configured_log_dir(root_path)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / os.getenv("TRACKIFY_LOG_FILE", DEFAULT_LOG_FILE)

    root_logger = logging.getLogger()
    root_logger.setLevel(_configured_level())
    _remove_existing_framework_handlers(root_logger)

    handler, log_path = _create_file_handler(log_path, root_path)
    handler.setLevel(_configured_level())
    handler.setFormatter(_formatter())
    handler.addFilter(TestContextFilter())
    setattr(handler, _FRAMEWORK_HANDLER_ATTR, True)
    root_logger.addHandler(handler)

    logging.captureWarnings(True)
    _quiet_noisy_dependencies()
    return log_path


def start_test_log_capture(nodeid: str) -> TestLogCapture:
    token = _TEST_NODEID.set(nodeid)
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setLevel(_configured_level())
    handler.setFormatter(_formatter())
    handler.addFilter(TestContextFilter())
    logging.getLogger().addHandler(handler)
    return TestLogCapture(nodeid=nodeid, handler=handler, stream=stream, token=token)


def stop_test_log_capture(capture: TestLogCapture) -> None:
    root_logger = logging.getLogger()
    root_logger.removeHandler(capture.handler)
    capture.handler.close()
    _TEST_NODEID.reset(capture.token)


def get_test_log_text(capture: TestLogCapture | None) -> str:
    if capture is None:
        return ""
    return capture.stream.getvalue()


def _configured_level() -> int:
    value = os.getenv("TRACKIFY_LOG_LEVEL", DEFAULT_LOG_LEVEL).strip().upper()
    return getattr(logging, value, logging.INFO)


def _configured_log_dir(root_dir: Path) -> Path:
    configured = os.getenv("TRACKIFY_LOG_DIR")
    path = Path(configured) if configured else DEFAULT_LOG_DIR
    if path.is_absolute():
        return path
    return root_dir / path


def _formatter() -> logging.Formatter:
    return logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)


def _remove_existing_framework_handlers(root_logger: logging.Logger) -> None:
    for handler in list(root_logger.handlers):
        if getattr(handler, _FRAMEWORK_HANDLER_ATTR, False):
            root_logger.removeHandler(handler)
            handler.close()


def _create_file_handler(log_path: Path, root_path: Path) -> tuple[logging.FileHandler, Path]:
    try:
        return logging.FileHandler(log_path, mode="w", encoding="utf-8"), log_path
    except OSError:
        fallback_name = _fallback_log_name(log_path)
        fallback_path = log_path.with_name(fallback_name)
        try:
            return logging.FileHandler(fallback_path, mode="w", encoding="utf-8"), fallback_path
        except OSError:
            temp_dir = Path(tempfile.gettempdir()) / "trackify-qa-logs"
            temp_dir.mkdir(parents=True, exist_ok=True)
            temp_path = temp_dir / fallback_name
            return logging.FileHandler(temp_path, mode="w", encoding="utf-8"), temp_path


def _fallback_log_name(log_path: Path) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{log_path.stem}-{os.getpid()}-{timestamp}{log_path.suffix}"


def _quiet_noisy_dependencies() -> None:
    if _configured_level() <= logging.DEBUG:
        return
    for logger_name in ("appium", "selenium", "urllib3"):
        logging.getLogger(logger_name).setLevel(logging.WARNING)
