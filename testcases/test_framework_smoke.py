"""Framework self-check only: this is not a business test case."""

from __future__ import annotations

from pathlib import Path

import allure
import pytest

from common.assertions import assert_text, assert_title, assert_visible
from pages.smoke_page import SmokePage

pytestmark = pytest.mark.smoke


@allure.epic("测试框架")
@allure.feature("基础能力")
@allure.story("浏览器、页面对象与报告链路")
@allure.title("有头浏览器完成基础交互并生成截图附件")
@allure.severity(allure.severity_level.CRITICAL)
def test_framework_smoke(page_factory) -> None:
    smoke_page = page_factory(SmokePage)
    local_page = Path(__file__).resolve().parents[1] / "testdata" / "smoke" / "index.html"

    with allure.step("打开本地自检页面"):
        smoke_page.goto(local_page.as_uri())

    with allure.step("检查初始页面"):
        assert_visible(smoke_page.heading)
        assert_title(smoke_page.page, "UI 自动化框架自检")

    with allure.step("填写并提交表单"):
        smoke_page.enter_name("Playwright + Pytest")
        smoke_page.submit()

    with allure.step("断言交互结果并附加截图"):
        assert_visible(smoke_page.result)
        assert_text(smoke_page.result, "你好，Playwright + Pytest！")
        screenshot = smoke_page.screenshot("framework_smoke.png", attach_to_allure=True)
        assert screenshot.is_file()
