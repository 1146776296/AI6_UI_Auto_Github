"""Pytest integration shared by the test suite."""

from __future__ import annotations

import pytest
from loguru import logger
from playwright.sync_api import Page

from common.logger import configure_logging
from common.screenshot import capture_failure_screenshot
from config.settings import SettingsError, get_settings

pytest_plugins = ("fixtures.browser", "fixtures.pages")


def pytest_configure(config: pytest.Config) -> None:
    try:
        settings = get_settings()
    except SettingsError as exc:
        raise pytest.UsageError(f"环境变量配置错误：{exc}") from exc
    try:
        configure_logging(level=settings.log_level)
    except OSError as exc:
        raise pytest.UsageError(f"无法初始化日志文件：{exc}") from exc


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    report = yield
    if report.failed and report.when in {"setup", "call"}:
        settings = get_settings()
        if settings.screenshot_on_failure:
            seen: set[int] = set()
            for value in getattr(item, "funcargs", {}).values():
                if isinstance(value, Page) and id(value) not in seen:
                    seen.add(id(value))
                    capture_failure_screenshot(value, test_name=report.nodeid)
    return report


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when == "call":
        if report.passed:
            logger.info("测试通过：{}（{:.3f}s）", report.nodeid, report.duration)
        elif report.failed:
            logger.error("测试失败：{}（{:.3f}s）\n{}", report.nodeid, report.duration, report.longreprtext)
        elif report.skipped:
            logger.warning("测试跳过：{}", report.nodeid)
    elif report.failed:
        logger.error(
            "测试{}阶段失败：{}（{:.3f}s）\n{}",
            report.when,
            report.nodeid,
            report.duration,
            report.longreprtext,
        )
    elif report.when == "setup" and report.skipped:
        logger.warning("测试在准备阶段跳过：{}", report.nodeid)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    logger.info("测试会话结束，Pytest 退出码：{}", int(exitstatus))
