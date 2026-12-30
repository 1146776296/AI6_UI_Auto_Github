"""SauceDemo 购物车页面对象。"""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from common.base_page import BasePage


class CartPage(BasePage):
    """封装购物车页面和按商品名称定位商品信息的方法。"""

    URL_PATTERN = re.compile(r"^https://www\.saucedemo\.com/cart\.html(?:[?#].*)?$")

    @property
    def page_title(self) -> Locator:
        return self.page.locator('[data-test="title"]')

    @property
    def cart_list(self) -> Locator:
        return self.page.locator('[data-test="cart-list"]')

    @property
    def cart_items(self) -> Locator:
        return self.page.locator('[data-test="inventory-item"]')

    @property
    def checkout_button(self) -> Locator:
        return self.page.locator('[data-test="checkout"]')

    def proceed_to_checkout(self) -> None:
        self.click(self.checkout_button)

    def item(self, product_name: str) -> Locator:
        return self.cart_items.filter(has=self.page.get_by_text(product_name, exact=True))

    def item_name(self, product_name: str) -> Locator:
        return self.item(product_name).locator('[data-test="inventory-item-name"]')

    def item_quantity(self, product_name: str) -> Locator:
        return self.item(product_name).locator('[data-test="item-quantity"]')

    def item_price(self, product_name: str) -> Locator:
        return self.item(product_name).locator('[data-test="inventory-item-price"]')
