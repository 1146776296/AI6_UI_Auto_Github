"""Page-object factories bound to the current browser page."""

from __future__ import annotations

from typing import TypeVar

import pytest

from common.base_page import BasePage
from config.settings import Settings

PageObjectT = TypeVar("PageObjectT", bound=BasePage)


@pytest.fixture
def page_factory(page, settings: Settings):
    def build(page_class: type[PageObjectT]) -> PageObjectT:
        return page_class(page, settings.base_url)

    return build


@pytest.fixture
def authenticated_page_factory(authenticated_page, settings: Settings):
    def build(page_class: type[PageObjectT]) -> PageObjectT:
        return page_class(authenticated_page, settings.base_url)

    return build
