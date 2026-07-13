from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_file_name(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("_")
    return cleaned[:120] or "screenshot"


def _resolve_output_dir(output_dir: str) -> Path:
    path = Path(output_dir)
    return path if path.is_absolute() else ROOT_DIR / path


def save_failure_screenshot(driver, test_name: str, output_dir: str = "reports/screenshots") -> Path | None:
    target_dir = _resolve_output_dir(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{safe_file_name(test_name)}_{_timestamp()}.png"
    try:
        driver.save_screenshot(str(target))
    except Exception:
        return None
    return target


def save_failure_page_source(driver, test_name: str, output_dir: str = "reports/page-source") -> Path | None:
    target_dir = _resolve_output_dir(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{safe_file_name(test_name)}_{_timestamp()}.xml"
    try:
        target.write_text(driver.page_source, encoding="utf-8")
    except Exception:
        return None
    return target
