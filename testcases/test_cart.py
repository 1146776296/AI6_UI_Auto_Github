"""Cart001：购物车。"""

from __future__ import annotations

import allure
import pytest

from common.assertions import assert_count, assert_text, assert_url, assert_visible
from common.testdata import load_json
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.cart


def _standard_user() -> dict[str, str]:
    return load_json("testdata/login_data.json")["standard_user"]


def _expected_product() -> dict[str, str]:
    return load_json("testdata/cart_data.json")["product"]


@allure.id("Cart001")
@allure.epic("SauceDemo 商城")
@allure.feature("购物车")
@allure.story("添加商品并查看购物车")
@allure.title("Cart001 购物车")
@allure.description("标准用户登录后把指定商品加入购物车，进入购物车核对商品名称、单价和数量。")
@allure.severity(allure.severity_level.CRITICAL)
def test_cart001_view_cart(page_factory) -> None:
    login_page = page_factory(LoginPage)

    with allure.step("步骤 1：打开商城网站"):
        login_page.open_login_page()

    with allure.step("步骤 2：登录"):
        # 账号只在测试函数内读取，避免 pytest 将含密码的 Fixture 值写入失败堆栈。
        standard_user = _standard_user()
        login_page.login(standard_user["username"], standard_user["password"])
        inventory_page = page_factory(InventoryPage)
        assert_url(inventory_page.page, InventoryPage.URL_PATTERN)
        assert_visible(inventory_page.inventory_list)

    product = _expected_product()
    with allure.step("步骤 3：选择商品添加到购物车"):
        inventory_page.add_product_to_cart(product["name"])
        assert_visible(inventory_page.cart_badge)
        assert_text(inventory_page.cart_badge, product["quantity"])

    with allure.step("步骤 4：进入购物车查看商品信息"):
        inventory_page.open_cart()
        cart_page = page_factory(CartPage)
        assert_url(cart_page.page, CartPage.URL_PATTERN)
        assert_visible(cart_page.page_title)
        assert_text(cart_page.page_title, "Your Cart")
        assert_visible(cart_page.cart_list)
        assert_count(cart_page.cart_items, 1)
        assert_text(cart_page.item_name(product["name"]), product["name"])
        assert_text(cart_page.item_price(product["name"]), product["price"])
        assert_text(cart_page.item_quantity(product["name"]), product["quantity"])
