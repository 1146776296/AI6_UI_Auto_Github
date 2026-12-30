"""SauceDemo 登录页面对象。"""

from __future__ import annotations

from playwright.sync_api import Locator

from common.base_page import BasePage


class LoginPage(BasePage):
    """封装登录页的元素定位和登录操作。

    用户名和密码只传递给 BasePage.fill，不在页面对象内写带参数的 Allure 步骤，
    避免密码被 Allure 记录为步骤参数。
    """

    URL = "https://www.saucedemo.com/"

    @property
    def login_form(self) -> Locator:
        return self.page.get_by_role("form", name="Login")

    @property
    def username_input(self) -> Locator:
        return self.page.locator('[data-test="username"]')

    @property
    def password_input(self) -> Locator:
        return self.page.locator('[data-test="password"]')

    @property
    def login_button(self) -> Locator:
        return self.page.locator('[data-test="login-button"]')

    def open_login_page(self) -> None:
        self.goto(self.URL)

    def enter_username(self, username: str) -> None:
        self.fill(self.username_input, username)

    def enter_password(self, password: str) -> None:
        self.fill(self.password_input, password)

    def submit_login(self) -> None:
        self.click(self.login_button)

    def login(self, username: str, password: str) -> None:
        """执行一次完整登录；不在方法上使用带参数的 Allure 步骤，避免泄露密码。"""
        self.enter_username(username)
        self.enter_password(password)
        self.submit_login()
