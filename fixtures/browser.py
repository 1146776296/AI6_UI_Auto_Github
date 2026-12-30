"""Browser, context and managed page fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from loguru import logger

from common.browser import BrowserSession
from config.settings import Settings, get_settings


def _close_page(page) -> None:
    try:
        if not page.is_closed():
            page.close()
    except Exception as exc:
        logger.warning("关闭页面时出错，原始测试结果不受影响：{}", exc)


def _close_context(context) -> None:
    try:
        context.close()
    except Exception as exc:
        logger.warning("关闭浏览器上下文时出错，原始测试结果不受影响：{}", exc)


@pytest.fixture(scope="session")
def settings() -> Settings:
    return get_settings()


@pytest.fixture(scope="session")
def browser_session(settings: Settings):
    session = BrowserSession(settings)
    session.start()
    yield session
    session.close()


@pytest.fixture
def context(browser_session: BrowserSession):
    browser_context = browser_session.new_context()
    yield browser_context
    _close_context(browser_context)


@pytest.fixture
def page(context):
    current_page = context.new_page()
    yield current_page
    _close_page(current_page)


@pytest.fixture
def auth_storage_state(settings: Settings) -> Path:
    """Validate the configured Playwright storage state only when a test needs it."""
    path = settings.auth_storage_state
    if path is None:
        pytest.fail(
            "请求登录态页面必须设置环境变量 AUTH_STORAGE_STATE，"
            "指向 Playwright 保存的 storage_state JSON 文件。",
            pytrace=False,
        )
    if not path.is_file():
        pytest.fail(f"登录态文件不存在：{path}", pytrace=False)
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        pytest.fail(f"无法读取登录态文件 {path}：{exc}", pytrace=False)
    if not isinstance(payload, dict):
        pytest.fail(f"登录态文件格式无效，应为 JSON 对象：{path}", pytrace=False)
    return path


@pytest.fixture
def authenticated_context(browser_session: BrowserSession, auth_storage_state: Path):
    browser_context = browser_session.new_context(storage_state=auth_storage_state)
    yield browser_context
    _close_context(browser_context)


@pytest.fixture
def authenticated_page(
    authenticated_context,
):
    current_page = authenticated_context.new_page()
    yield current_page
    _close_page(current_page)
