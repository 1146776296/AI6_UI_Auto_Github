"""Base page object with the common browser actions used by concrete pages."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit
from uuid import uuid4

from loguru import logger
from playwright.sync_api import Locator, Page

from common.paths import SCREENSHOTS_DIR
from common.screenshot import attach_screenshot, save_screenshot


class BasePage:
    """Common actions only; concrete pages own their locators and business steps."""

    def __init__(self, page: Page, base_url: str | None = None) -> None:
        self.page = page
        self.base_url = base_url

    def _resolve_url(self, url: str) -> str:
        target = url.strip()
        if not target:
            raise ValueError("导航地址不能为空")
        if urlsplit(target).scheme:
            return target
        if not self.base_url:
            raise RuntimeError(
                f"无法打开相对地址 {target!r}：请设置环境变量 BASE_URL，或传入完整 URL。"
            )
        return urljoin(self.base_url.rstrip("/") + "/", target)

    def goto(self, url: str) -> None:
        resolved = self._resolve_url(url)
        logger.info("打开页面：{}", resolved)
        self.page.goto(resolved)

    def click(self, locator: Locator, **kwargs: Any) -> None:
        logger.info("点击元素：{}", locator)
        locator.click(**kwargs)

    def fill(self, locator: Locator, value: str, **kwargs: Any) -> None:
        # 输入值可能包含凭据，日志中只记录定位器。
        logger.info("填写元素：{}", locator)
        locator.fill(value, **kwargs)

    def press(self, locator: Locator, key: str, **kwargs: Any) -> None:
        logger.info("按键 {}：{}", key, locator)
        locator.press(key, **kwargs)

    def select_option(self, locator: Locator, value: str | list[str], **kwargs: Any) -> list[str]:
        logger.info("选择选项：{}", locator)
        return locator.select_option(value=value, **kwargs)

    def get_text(self, locator: Locator, **kwargs: Any) -> str:
        logger.debug("读取元素文本：{}", locator)
        return locator.inner_text(**kwargs)

    def get_url(self) -> str:
        return self.page.url

    def get_title(self) -> str:
        return self.page.title()

    def screenshot(
        self,
        path: str | Path | None = None,
        *,
        full_page: bool = True,
        attach_to_allure: bool = False,
    ) -> Path:
        """Save a screenshot under reports/artifacts by default."""
        if path is None:
            target = SCREENSHOTS_DIR / (
                f"page_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{uuid4().hex[:8]}.png"
            )
        else:
            target = Path(path)
            if not target.is_absolute():
                target = SCREENSHOTS_DIR / target
            if not target.suffix:
                target = target.with_suffix(".png")

        logger.info("保存截图：{}", target)
        saved = save_screenshot(self.page, target, full_page=full_page)
        if attach_to_allure:
            attach_screenshot(saved, f"页面截图 - {saved.name}")
        return saved
