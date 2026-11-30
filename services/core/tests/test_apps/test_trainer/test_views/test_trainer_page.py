"""Tests of the page that deals push/fold spots and judges the answers."""

from collections.abc import Mapping
from http import HTTPStatus
from types import MappingProxyType
from typing import Final
from urllib.parse import urlencode
from uuid import uuid7

import re

import pytest
from django.test import Client
from django.urls import reverse

_PAGE: Final = reverse('trainer:trainer')
_QUERY: Final = MappingProxyType({
    'players': '2',
    'position': 'SB',
    'kind': 'open',
    'low': '5',
    'high': '10',
    'difficulty': 'natural',
    'model': 'icm',
})


def _page(client: Client, query: Mapping[str, str] = _QUERY) -> str:
    """Returns the page dealt for the query, its whitespace collapsed."""
    response = client.get(_PAGE, query)
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


def _answered(client: Client, choice: str) -> str:
    """Deals a spot, answers it and returns the page, its whitespace collapsed."""
    deal = client.get(_PAGE, _QUERY).context['deal']
    path = f'{_PAGE}?{urlencode(_QUERY)}'
    response = client.post(path, {'deal': deal, 'choice': choice})
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


@pytest.mark.django_db
def test_page_shows_the_table_and_the_buttons(client: Client) -> None:
    page = _page(client)

    assert 'SB (вы)' in page
    assert 'Все сбросили до вас. Пуш или фолд?' in page
    assert 'name="choice" value="play"' in page
    assert 'name="players"' in page


@pytest.mark.django_db
def test_answer_shows_the_verdict_with_the_evs(client: Client) -> None:
    page = _answered(client, 'fold')

    assert any(title in page for title in ('Верно', 'Почти без разницы', 'Ошибка'))
    shown = ('EV: фолд', 'Следующая раздача', 'Диапазон пуша SB')
    assert all(text in page for text in shown)
    assert page.count('aria-current="true"') == 2
    assert '<summary>EV: розыгрыш минус фолд</summary>' in page


@pytest.mark.django_db
def test_settings_no_seat_can_face_are_explained(client: Client) -> None:
    page = _page(client, {**_QUERY, 'position': 'BB'})

    assert 'Ни одно место за столом не встречает такое решение.' in page


@pytest.mark.django_db
def test_unknown_deal_is_not_found(client: Client) -> None:
    response = client.post(_PAGE, {'deal': str(uuid7()), 'choice': 'fold'})

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_home_page_is_the_trainer(client: Client) -> None:
    response = client.get('/')

    assert 'Тренажёр пуш/фолд' in response.content.decode()


@pytest.mark.django_db
def test_verdict_shows_the_rating_change(client: Client) -> None:
    page = _answered(client, 'play')

    assert re.search(r'Рейтинг, 2 игрока: 1[45]\d\d\? \([+-]\d+\.\d\)', page)
