"""Tests of the web components of the site in a real browser."""

import os
from collections.abc import Iterator
from typing import Final

import pytest
from playwright.sync_api import Browser, Page, Playwright, expect, sync_playwright

_CORE: Final = os.environ.get('CORE_URL', 'http://localhost:8000')
_STAFF: Final = os.environ.get('STAFF', 'browser-staff')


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
    context = browser.new_context(base_url=_CORE)
    yield context.new_page()
    context.close()


@pytest.fixture
def staff(page: Page) -> Iterator[Page]:
    """Signs staff in and puts back the theme of the site they found."""
    page.goto('/admin/login/?next=/')
    page.locator('input[name="username"]').fill(_STAFF)
    page.locator('input[name="password"]').fill(_STAFF)
    page.locator('input[type="submit"]').click()
    found = page.locator('html').get_attribute('data-theme') or 'bold'
    yield page
    page.goto('/')
    page.get_by_label('Тема').select_option(found)
    expect(page.locator('html')).to_have_attribute('data-theme', found)


def test_staff_choice_restyles_the_site_at_once(staff: Page) -> None:
    staff.goto('/')

    staff.get_by_label('Тема').select_option('classic')

    expect(staff.locator('html')).to_have_attribute('data-theme', 'classic')


def test_visitors_see_the_theme_staff_chose(staff: Page, browser: Browser) -> None:
    staff.goto('/')
    staff.get_by_label('Тема').select_option('warm')
    expect(staff.locator('html')).to_have_attribute('data-theme', 'warm')
    visitor = browser.new_context(base_url=_CORE)

    page = visitor.new_page()
    page.goto('/')

    expect(page.locator('html')).to_have_attribute('data-theme', 'warm')
    visitor.close()
