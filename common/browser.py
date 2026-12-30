"""Playwright browser lifecycle and isolated contexts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from loguru import logger
from playwright.sync_api import Browser, BrowserContext, Playwright, expect, sync_playwright

from config.settings import Settings


class BrowserSession:
    """Own one Playwright driver and browser for the Pytest session."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None

    def start(self) -> Browser:
        if self._browser is not None:
            return self._browser

        self._playwright = sync_playwright().start()
        try:
            browser_type = getattr(self._playwright, self._settings.browser)
            self._browser = browser_type.launch(
                headless=self._settings.headless,
                slow_mo=self._settings.slow_mo_ms,
            )
            expect.set_options(timeout=self._settings.default_timeout_ms)
        except Exception as exc:
            logger.exception("浏览器启动失败：{}", exc)
            self.close()
            mode = "无头" if self._settings.headless else "有头"
            raise RuntimeError(
                f"无法以{mode}模式启动 {self._settings.browser}。"
                f"请确认已执行 `python -m playwright install {self._settings.browser}`，"
                "且有头模式需要可用的桌面会话（CI 可设置 HEADLESS=true）。"
                f"原始错误：{exc}"
            ) from exc

        mode = "无头" if self._settings.headless else "有头"
        logger.info("浏览器已启动：{}，{}模式，slow_mo={}ms", self._settings.browser, mode, self._settings.slow_mo_ms)
        return self._browser

    @property
    def browser(self) -> Browser:
        if self._browser is None:
            raise RuntimeError("浏览器尚未启动，请先调用 BrowserSession.start()")
        return self._browser

    def new_context(self, *, storage_state: Path | None = None) -> BrowserContext:
        """Create an isolated context with the configured timeout and viewport."""
        options: dict[str, Any] = {
            "viewport": {
                "width": self._settings.viewport_width,
                "height": self._settings.viewport_height,
            }
        }
        if storage_state is not None:
            options["storage_state"] = str(storage_state)

        context = self.browser.new_context(**options)
        try:
            context.set_default_timeout(self._settings.default_timeout_ms)
            context.set_default_navigation_timeout(self._settings.default_timeout_ms)
        except Exception:
            context.close()
            raise
        logger.debug(
            "创建浏览器上下文：视口={}x{}，登录态={}",
            self._settings.viewport_width,
            self._settings.viewport_height,
            "已加载" if storage_state is not None else "无",
        )
        return context

    def close(self) -> None:
        """Close both resources; safe to call after a partial startup or more than once."""
        browser, self._browser = self._browser, None
        if browser is not None:
            try:
                browser.close()
                logger.info("浏览器已关闭")
            except Exception as exc:
                logger.warning("关闭浏览器时出错：{}", exc)

        playwright, self._playwright = self._playwright, None
        if playwright is not None:
            try:
                playwright.stop()
            except Exception as exc:
                logger.warning("停止 Playwright 时出错：{}", exc)
