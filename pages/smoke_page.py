"""A site-independent page object used to verify the framework itself."""

from __future__ import annotations

import allure
from playwright.sync_api import Locator

from common.base_page import BasePage


class SmokePage(BasePage):
    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="UI 自动化框架自检", level=1)

    @property
    def name_input(self) -> Locator:
        return self.page.get_by_label("测试名称")

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="生成问候")

    @property
    def result(self) -> Locator:
        return self.page.get_by_role("status")

    @allure.step("填写测试名称")
    def enter_name(self, name: str) -> None:
        self.fill(self.name_input, name)

    @allure.step("提交自检表单")
    def submit(self) -> None:
        self.click(self.submit_button)
