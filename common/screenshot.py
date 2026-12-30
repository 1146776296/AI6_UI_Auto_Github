"""Screenshot persistence and Allure attachments."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import allure
from loguru import logger
from playwright.sync_api import Page

from common.paths import FAILURE_SCREENSHOTS_DIR


def _safe_filename(value: str, fallback: str = "test") -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", value)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ._")
    return (cleaned[:100].rstrip(" ._")) or fallback


def save_screenshot(page: Page, target: Path, *, full_page: bool = True) -> Path:
    """Save a PNG and let filesystem errors reach the caller."""
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(target), full_page=full_page)
    return target


def attach_screenshot(target: Path, name: str) -> None:
    """Attach an existing image to the current Allure test or fixture context."""
    allure.attach.file(
        str(target),
        name=name,
        attachment_type=allure.attachment_type.PNG,
    )


def capture_failure_screenshot(page: Page, test_name: str) -> Path | None:
    """Try to preserve evidence of a failure without masking the original error."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    target = FAILURE_SCREENSHOTS_DIR / f"{_safe_filename(test_name)}_{stamp}.png"
    try:
        if page.is_closed():
            logger.warning("页面已关闭，无法保存失败截图：{}", test_name)
            return None
        save_screenshot(page, target, full_page=True)
        attach_screenshot(target, f"失败截图 - {test_name}")
    except Exception as exc:
        logger.warning("保存或附加失败截图时出错，原始测试结果不受影响：{}", exc)
        try:
            target.unlink(missing_ok=True)
        except OSError:
            pass
        return None

    logger.info("失败截图已保存并附加到 Allure：{}", target)
    return target
