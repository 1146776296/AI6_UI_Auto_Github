"""TC001：用户登录。"""

from __future__ import annotations

import allure
import pytest

from common.assertions import assert_text, assert_title, assert_url, assert_visible
from common.testdata import load_json
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.login


def _load_standard_user() -> dict[str, str]:
    return load_json("testdata/login_data.json")["standard_user"]


@allure.id("TC001")
@allure.epic("SauceDemo 商城")
@allure.feature("用户认证")
@allure.story("用户登录")
@allure.title("TC001 用户登录")
@allure.description("标准用户使用有效用户名和密码登录 SauceDemo，验证能够进入商品列表页面。")
@allure.severity(allure.severity_level.CRITICAL)
def test_tc001_user_login(page_factory) -> None:
    login_page = page_factory(LoginPage)

    with allure.step("步骤 1：打开商城网站"):
        login_page.open_login_page()

    with allure.step("步骤 2：进入登录页面"):
        assert_title(login_page.page, "Swag Labs")
        assert_visible(login_page.login_form)

    with allure.step("步骤 3：输入用户名和密码"):
        # 在函数内读取，避免 pytest 把含密码的 Fixture 参数值写入失败堆栈。
        standard_user = _load_standard_user()
        login_page.enter_username(standard_user["username"])
        login_page.enter_password(standard_user["password"])

    with allure.step("步骤 4：点击登录按钮"):
        login_page.submit_login()

    with allure.step("步骤 5：检查登录是否成功"):
        inventory_page = page_factory(InventoryPage)
        assert_url(inventory_page.page, InventoryPage.URL_PATTERN)
        assert_visible(inventory_page.page_title)
        assert_text(inventory_page.page_title, "Products")
        assert_visible(inventory_page.menu_button)
        assert_visible(inventory_page.inventory_list)
