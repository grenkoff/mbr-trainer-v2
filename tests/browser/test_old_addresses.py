"""Tests of the hashes of the old one-page site in a real browser."""

import re

import pytest
from playwright.sync_api import Page, expect

from conftest import CORE


@pytest.mark.parametrize(
    ('old', 'new'),
    [
        ('#upload', '/upload/'),
        ('#stats', '/stats/'),
        ('#mistakes', '/mistakes/'),
        ('#opponents', '/opponents/'),
        ('#trainer/BR123', '/mistakes/BR123/'),
    ],
)
def test_old_hash_opens_its_new_page(page: Page, old: str, new: str) -> None:
    page.goto(f'/{old}')

    expect(page).to_have_url(f'{CORE}{new}')


@pytest.mark.parametrize('old', ['#trainer', '#nowhere'])
def test_other_hashes_stay_on_the_trainer(page: Page, old: str) -> None:
    page.goto(f'/{old}')

    expect(page.get_by_role('heading', name='Тренажёр пуш/фолд')).to_be_visible()
    expect(page).to_have_url(re.compile(f'/{old}$'))
