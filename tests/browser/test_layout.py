"""Tests of how the pages use the window."""

from typing import Final

from playwright.sync_api import Page, ViewportSize, expect

_WIDE: Final = ViewportSize(width=1920, height=1080)
_GUTTERS: Final = 80


def test_page_spans_the_full_width(page: Page) -> None:
    page.set_viewport_size(_WIDE)
    page.goto('/')

    box = page.locator('main').bounding_box()

    assert box
    assert box['width'] >= _WIDE['width'] - _GUTTERS
