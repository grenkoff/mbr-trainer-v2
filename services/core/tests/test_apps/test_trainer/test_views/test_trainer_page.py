"""Tests of the page that deals push/fold spots and judges the answers."""

import re
from collections.abc import Mapping
from http import HTTPStatus
from types import MappingProxyType
from typing import Final
from urllib.parse import urlencode
from uuid import uuid7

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
@pytest.mark.parametrize(
    'text',
    [
        'SB (вы)',
        'Банк',
        'aria-label="Дилер"',
        'Все сбросили до вас. Пуш или фолд?',
        'name="choice" value="play"',
        'name="players"',
        '<option value="history">Из истории</option>',
    ],
)
def test_page_shows_the_table_and_the_buttons(client: Client, text: str) -> None:
    assert text in _page(client)


@pytest.mark.django_db
def test_answer_shows_the_verdict_with_the_evs(client: Client) -> None:
    page = _answered(client, 'fold')

    assert any(title in page for title in ('Верно', 'Почти без разницы', 'Ошибка'))
    shown = ('EV: фолд', 'Следующая раздача', 'Диапазон пуша SB')
    assert all(text in page for text in shown)
    assert page.count('aria-current="true"') == 2
    assert '<summary>EV: розыгрыш минус фолд</summary>' in page
    assert re.search(r'Рейтинг, 2 игрока: 1[45]\d\d\? \([+-]\d+\.\d\)', page)


@pytest.mark.django_db
@pytest.mark.parametrize(
    ('changed', 'problem'),
    [
        (
            {'position': 'BB'},
            'Ни одно место за столом не встречает такое решение.',
        ),
        (
            {'stacks': 'history'},
            'В истории нет финального стола с вашим стеком в этих пределах.',
        ),
    ],
)
def test_settings_that_deal_nothing_are_explained(
    client: Client,
    changed: dict[str, str],
    problem: str,
) -> None:
    assert problem in _page(client, {**_QUERY, **changed})


@pytest.mark.django_db
def test_unknown_deal_is_not_found(client: Client) -> None:
    response = client.post(_PAGE, {'deal': str(uuid7()), 'choice': 'fold'})

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_home_page_is_the_trainer(client: Client) -> None:
    response = client.get('/')

    assert 'Тренажёр пуш/фолд' in response.content.decode()
