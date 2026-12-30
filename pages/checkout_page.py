"""SauceDemo 结算信息页与订单确认页面对象。"""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from common.base_page import BasePage


class CheckoutPage(BasePage):
    """封装结算信息填写、进入订单确认页和在提交前取消订单的操作。"""

    INFORMATION_URL_PATTERN = re.compile(
        r"^https://www\.saucedemo\.com/checkout-step-one\.html(?:[?#].*)?$"
    )
    OVERVIEW_URL_PATTERN = re.compile(
        r"^https://www\.saucedemo\.com/checkout-step-two\.html(?:[?#].*)?$"
    )
    COMPLETE_URL_PATTERN = re.compile(
        r"^https://www\.saucedemo\.com/checkout-complete\.html(?:[?#].*)?$"
    )

    @property
    def page_title(self) -> Locator:
        return self.page.locator('[data-test="title"]')

    @property
    def first_name_input(self) -> Locator:
        return self.page.locator('[data-test="firstName"]')

    @property
    def last_name_input(self) -> Locator:
        return self.page.locator('[data-test="lastName"]')

    @property
    def postal_code_input(self) -> Locator:
        return self.page.locator('[data-test="postalCode"]')

    @property
    def continue_button(self) -> Locator:
        return self.page.locator('[data-test="continue"]')

    @property
    def cancel_button(self) -> Locator:
        return self.page.locator('[data-test="cancel"]')

    @property
    def finish_button(self) -> Locator:
        return self.page.locator('[data-test="finish"]')

    @property
    def order_complete_header(self) -> Locator:
        return self.page.locator('[data-test="complete-header"]')

    @property
    def order_items(self) -> Locator:
        return self.page.locator('[data-test="inventory-item"]')

    def item(self, product_name: str) -> Locator:
        return self.order_items.filter(has=self.page.get_by_text(product_name, exact=True))

    def item_name(self, product_name: str) -> Locator:
        return self.item(product_name).locator('[data-test="inventory-item-name"]')

    def item_price(self, product_name: str) -> Locator:
        return self.item(product_name).locator('[data-test="inventory-item-price"]')

    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.fill(self.first_name_input, first_name)
        self.fill(self.last_name_input, last_name)
        self.fill(self.postal_code_input, postal_code)

    def continue_to_overview(self) -> None:
        self.click(self.continue_button)

    def cancel_checkout(self) -> None:
        self.click(self.cancel_button)
