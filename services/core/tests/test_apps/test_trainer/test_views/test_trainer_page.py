"""Tests of the page that deals push/fold spots and judges the answers."""

from http import HTTPStatus
from typing import Final
from urllib.parse import urlencode
from uuid import uuid7

import pytest
from django.http import HttpResponse
from django.test import Client
from django.urls import reverse

_PAGE: Final = reverse('trainer:trainer')
_QUERY: Final = {
    'players': '2',
    'position': 'SB',
    'kind': 'open',
    'low': '5',
    'high': '10',
    'difficulty': 'natural',
    'model': 'icm',
}


def _text(response: HttpResponse) -> str:
    """Returns the page with its whitespace collapsed."""
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


@pytest.mark.django_db
def test_page_shows_the_table_and_the_buttons(client: Client) -> None:
    page = _text(client.get(_PAGE, _QUERY))

    assert 'SB (вы)' in page
    assert 'Все сбросили до вас. Пуш или фолд?' in page
    assert 'name="choice" value="play"' in page
    assert 'name="players"' in page


@pytest.mark.django_db
def test_answer_shows_the_verdict_with_the_evs(client: Client) -> None:
    deal = client.get(_PAGE, _QUERY).context['deal']

    answered = client.post(f'{_PAGE}?{urlencode(_QUERY)}', {'deal': deal, 'choice': 'fold'})

    page = _text(answered)
    assert any(title in page for title in ('Верно', 'Почти без разницы', 'Ошибка'))
    assert 'EV: фолд' in page
    assert 'Следующая раздача' in page


@pytest.mark.django_db
def test_settings_no_seat_can_face_are_explained(client: Client) -> None:
    page = _text(client.get(_PAGE, {**_QUERY, 'position': 'BB'}))

    assert 'Ни одно место за столом не встречает такое решение.' in page


@pytest.mark.django_db
def test_unknown_deal_is_not_found(client: Client) -> None:
    response = client.post(_PAGE, {'deal': str(uuid7()), 'choice': 'fold'})

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_home_page_is_the_trainer(client: Client) -> None:
    assert 'Тренажёр пуш/фолд' in _text(client.get('/'))
