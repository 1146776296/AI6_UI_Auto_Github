"""Order001：购物车订单取消。"""

from __future__ import annotations

import allure
import pytest

from common.assertions import assert_count, assert_text, assert_url, assert_visible
from common.testdata import load_json
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.order


def _standard_user() -> dict[str, str]:
    return load_json("testdata/login_data.json")["standard_user"]


def _order_data() -> dict[str, dict[str, str]]:
    return load_json("testdata/order_data.json")


@allure.id("Order001")
@allure.epic("SauceDemo 商城")
@allure.feature("订单")
@allure.story("结算取消")
@allure.title("Order001 购物车")
@allure.description("标准用户将商品加入购物车，填写结算信息并在订单确认页选择取消，验证订单未提交成功。")
@allure.severity(allure.severity_level.CRITICAL)
def test_order001_cancel_checkout(page_factory) -> None:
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

    order_data = _order_data()
    product = order_data["product"]
    customer = order_data["customer"]

    with allure.step("步骤 3：选择商品添加到购物车"):
        inventory_page.add_product_to_cart(product["name"])
        assert_visible(inventory_page.cart_badge)
        assert_text(inventory_page.cart_badge, product["quantity"])

    with allure.step("步骤 4：进入购物车查看商品"):
        inventory_page.open_cart()
        cart_page = page_factory(CartPage)
        assert_url(cart_page.page, CartPage.URL_PATTERN)
        assert_visible(cart_page.cart_list)
        assert_count(cart_page.cart_items, 1)
        assert_text(cart_page.item_name(product["name"]), product["name"])

    with allure.step("步骤 5：选择商品进行结算"):
        cart_page.proceed_to_checkout()
        checkout_page = page_factory(CheckoutPage)
        assert_url(checkout_page.page, CheckoutPage.INFORMATION_URL_PATTERN)
        assert_visible(checkout_page.page_title)
        assert_text(checkout_page.page_title, "Checkout: Your Information")
        assert_visible(checkout_page.first_name_input)

    with allure.step("步骤 6：填写结算信息"):
        checkout_page.fill_customer_info(
            customer["first_name"],
            customer["last_name"],
            customer["postal_code"],
        )
        checkout_page.continue_to_overview()
        assert_url(checkout_page.page, CheckoutPage.OVERVIEW_URL_PATTERN)
        assert_text(checkout_page.page_title, "Checkout: Overview")
        assert_count(checkout_page.order_items, 1)
        assert_text(checkout_page.item_name(product["name"]), product["name"])
        assert_text(checkout_page.item_price(product["name"]), product["price"])
        assert_visible(checkout_page.finish_button)

    with allure.step("步骤 7：提交订单时选择取消"):
        checkout_page.cancel_checkout()
        assert_url(checkout_page.page, InventoryPage.URL_PATTERN)
        assert_text(inventory_page.page_title, "Products")
        assert_count(checkout_page.order_complete_header, 0)
        assert_text(inventory_page.cart_badge, product["quantity"])
        inventory_page.open_cart()
        assert_url(cart_page.page, CartPage.URL_PATTERN)
        assert_count(cart_page.cart_items, 1)
        assert_text(cart_page.item_name(product["name"]), product["name"])
