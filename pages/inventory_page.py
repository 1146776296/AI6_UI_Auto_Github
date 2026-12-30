"""SauceDemo 登录后的商品列表页面对象。"""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from common.base_page import BasePage


class InventoryPage(BasePage):
    """封装商品列表页的登录成功标记、商品加购和进入购物车操作。"""

    URL_PATTERN = re.compile(r"^https://www\.saucedemo\.com/inventory\.html(?:[?#].*)?$")

    @property
    def page_title(self) -> Locator:
        return self.page.locator('[data-test="title"]')

    @property
    def menu_button(self) -> Locator:
        return self.page.get_by_role("button", name="Open Menu")

    @property
    def inventory_list(self) -> Locator:
        return self.page.locator('[data-test="inventory-list"]')

    @property
    def cart_link(self) -> Locator:
        return self.page.locator('[data-test="shopping-cart-link"]')

    @property
    def cart_badge(self) -> Locator:
        return self.page.locator('[data-test="shopping-cart-badge"]')

    def product_item(self, product_name: str) -> Locator:
        return self.page.locator('[data-test="inventory-item"]').filter(
            has=self.page.get_by_text(product_name, exact=True)
        )

    def add_to_cart_button(self, product_name: str) -> Locator:
        return self.product_item(product_name).get_by_role(
            "button",
            name="Add to cart",
            exact=True,
        )

    def add_product_to_cart(self, product_name: str) -> None:
        self.click(self.add_to_cart_button(product_name))

    def open_cart(self) -> None:
        self.click(self.cart_link)
