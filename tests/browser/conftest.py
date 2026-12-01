"""Browser shared by the tests of the web components."""

import os
from collections.abc import Iterator
from typing import Final

import pytest
from playwright.sync_api import Browser, Page, Playwright, sync_playwright

CORE: Final = os.environ.get('CORE_URL', 'http://localhost:8000')


@pytest.fixture(scope='module')
def playwright() -> Iterator[Playwright]:
    """Starts Playwright for the tests of the module."""
    with sync_playwright() as started:
        yield started


@pytest.fixture(scope='module')
def browser(playwright: Playwright) -> Iterator[Browser]:
    """Launches Chromium without a window."""
    launched = playwright.chromium.launch()
    yield launched
    launched.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    """Opens a page in a fresh context, with empty storage."""
    context = browser.new_context(base_url=CORE)
    yield context.new_page()
    context.close()
