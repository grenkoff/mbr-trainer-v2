"""Tests of how the pages use the window."""

from typing import Final

from playwright.sync_api import Page, ViewportSize, expect

_WIDE: Final = ViewportSize(width=1920, height=1080)
_LAPTOP: Final = ViewportSize(width=1280, height=720)
_PHONE: Final = ViewportSize(width=375, height=812)
_GUTTERS: Final = 80
_SCROLLS: Final = 'document.documentElement.scrollHeight > window.innerHeight'


def _scrolls(page: Page) -> bool:
    """Tells whether the page is taller than its window."""
    return bool(page.evaluate(_SCROLLS))


def test_page_spans_the_full_width(page: Page) -> None:
    page.set_viewport_size(_WIDE)
    page.goto('/')

    box = page.locator('main').bounding_box()

    assert box
    assert box['width'] >= _WIDE['width'] - _GUTTERS


def test_spot_fits_one_screen(page: Page) -> None:
    page.set_viewport_size(_LAPTOP)

    page.goto('/')

    expect(page.get_by_role('button', name='Фолд')).to_be_in_viewport(ratio=1)
    assert not _scrolls(page)


def test_judged_spot_fits_one_screen(page: Page) -> None:
    page.set_viewport_size(_LAPTOP)
    page.goto('/')

    page.get_by_role('button', name='Фолд').click()

    hand = page.get_by_role('link', name='Следующая раздача')
    expect(hand).to_be_in_viewport(ratio=1)
    grid = page.locator('table:has([aria-current])').first
    expect(grid).to_be_in_viewport(ratio=1)
    assert not _scrolls(page)


def test_phone_scrolls_the_trainer_as_one_column(page: Page) -> None:
    page.set_viewport_size(_PHONE)

    page.goto('/')

    assert _scrolls(page)


def test_phone_shows_the_table_before_the_rating(page: Page) -> None:
    page.set_viewport_size(_PHONE)
    page.goto('/')
    page.get_by_role('button', name='Фолд').click()
    expect(page.get_by_role('link', name='Следующая раздача')).to_be_visible()

    felt = page.locator('[data-felt]').bounding_box()
    rating = page.get_by_role('heading', name='Рейтинг', exact=True).bounding_box()

    assert felt
    assert rating
    assert felt['y'] < rating['y']
