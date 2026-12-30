"""Web-first UI assertions built on Playwright's expect implementation."""

from __future__ import annotations

from re import Pattern

from loguru import logger
from playwright.sync_api import Locator, Page, expect


def _show(value: object) -> str:
    text = repr(value)
    return text if len(text) <= 200 else text[:197] + "..."


def assert_visible(
    locator: Locator,
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言元素可见：{}", locator)
    try:
        expect(locator, message=message).to_be_visible(timeout=timeout)
    except AssertionError:
        logger.error("断言失败：元素应可见：{}", locator)
        raise


def assert_text(
    locator: Locator,
    expected: str | Pattern[str],
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言元素文本：{}，期望：{}", locator, _show(expected))
    try:
        expect(locator, message=message).to_have_text(expected, timeout=timeout)
    except AssertionError:
        logger.error("断言失败：元素文本不符合期望：{}", locator)
        raise


def assert_contains_text(
    locator: Locator,
    expected: str | Pattern[str],
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言元素包含文本：{}，期望：{}", locator, _show(expected))
    try:
        expect(locator, message=message).to_contain_text(expected, timeout=timeout)
    except AssertionError:
        logger.error("断言失败：元素文本未包含期望内容：{}", locator)
        raise


def assert_count(
    locator: Locator,
    expected: int,
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言元素数量：{}，期望：{}", locator, expected)
    try:
        expect(locator, message=message).to_have_count(expected, timeout=timeout)
    except AssertionError:
        logger.error("断言失败：元素数量不符合期望：{}", locator)
        raise


def assert_url(
    page: Page,
    expected: str | Pattern[str],
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言页面地址，期望：{}", _show(expected))
    try:
        expect(page, message=message).to_have_url(expected, timeout=timeout)
    except AssertionError:
        logger.error("断言失败：页面地址不符合期望，当前：{}", page.url)
        raise


def assert_title(
    page: Page,
    expected: str | Pattern[str],
    *,
    message: str | None = None,
    timeout: float | None = None,
) -> None:
    logger.info("断言页面标题，期望：{}", _show(expected))
    try:
        expect(page, message=message).to_have_title(expected, timeout=timeout)
    except AssertionError:
        logger.error("断言失败：页面标题不符合期望：{}", page.url)
        raise
