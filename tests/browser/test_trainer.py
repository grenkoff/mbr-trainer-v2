"""Tests of the trainer played from the keyboard and the mouse."""

import re
from typing import Final

import pytest
from playwright.sync_api import Locator, Page, expect

_BIG_BLINDS: Final = re.compile(r'^\d+\.\d bb$')
_CHIPS: Final = re.compile(r'^\d{1,3}( \d{3})*$')


def _next(page: Page) -> Locator:
    """Returns the link that deals the next spot once an answer is judged."""
    return page.get_by_role('link', name='Следующая раздача')


def _play(page: Page) -> Locator:
    """Returns the button that plays the spot."""
    return page.locator('button[name="choice"][value="play"]')


@pytest.mark.parametrize('key', ['f', 'а', 'a', 'ф', 'c', 'с'])
def test_keys_answer_the_spot(page: Page, key: str) -> None:
    page.goto('/')

    page.locator('body').dispatch_event('keydown', {'key': key})

    expect(_next(page)).to_be_visible()


@pytest.mark.parametrize('key', [' ', 'Enter'])
def test_key_deals_the_next_spot_once_judged(page: Page, key: str) -> None:
    page.goto('/')
    page.locator('button[name="choice"][value="fold"]').click()
    expect(_next(page)).to_be_visible()

    page.keyboard.press(key)

    expect(_play(page)).to_be_visible()


def test_keys_leave_the_settings_and_shortcuts_alone(page: Page) -> None:
    page.goto('/')

    page.locator('input[name="high"]').press('f')
    page.locator('body').press('Control+a')

    expect(_play(page)).to_be_visible()
    expect(_next(page)).to_have_count(0)


def test_right_click_on_the_felt_plays_the_spot(page: Page) -> None:
    page.goto('/')

    page.get_by_text('Банк', exact=True).click(button='right')

    expect(_next(page)).to_be_visible()


def test_click_on_an_amount_shows_every_amount_in_chips(page: Page) -> None:
    page.goto('/')

    page.get_by_text(_BIG_BLINDS).first.click()

    expect(page.get_by_text(_BIG_BLINDS)).to_have_count(0)
    expect(page.locator('[data-felt]').get_by_text(_CHIPS).first).to_be_visible()


def test_amounts_stay_in_chips_for_the_next_spots(page: Page) -> None:
    page.goto('/')
    page.get_by_text(_BIG_BLINDS).first.click()

    page.reload()

    expect(page.get_by_text(_BIG_BLINDS)).to_have_count(0)
