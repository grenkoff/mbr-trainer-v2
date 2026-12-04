"""Tests of the trainer page dealing overcalls of a shove and a call."""

from http import HTTPStatus
from types import MappingProxyType
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.trainer.views.forms import SettingsForm

_QUERY: Final = MappingProxyType({
    'position': 'BB',
    'kind': 'overcall',
    'low': '5',
    'high': '10',
    'difficulty': 'natural',
    'model': 'icm',
    'overcalls': 'on',
})


def _page(client: Client, players: str) -> str:
    """Returns the page dealt for the players, its whitespace collapsed."""
    response = client.get(reverse('trainer:trainer'), {**_QUERY, 'players': players})
    assert response.status_code == HTTPStatus.OK
    return ' '.join(response.content.decode().split())


@pytest.mark.django_db
def test_page_asks_to_overcall_a_shove_and_a_call(client: Client) -> None:
    page = _page(client, '3')

    assert 'BTN идёт all-in, SB коллирует. Оверколл или фолд?' in page
    assert 'class="ds-button"> Оверколл </button>' in page
    assert '<option value="overcall" selected>Оверколл</option>' in page


@pytest.mark.django_db
def test_page_refuses_overcalls_of_six_players(client: Client) -> None:
    assert 'Проверьте настройки' in _page(client, '6')


@pytest.mark.parametrize(
    ('model', 'players', 'valid'),
    [
        ('icm', '5', True),
        ('icm', '6', False),
        ('hrc', '3', True),
        ('hrc', '4', False),
    ],
)
def test_overcalls_fit_the_players_of_the_model(
    model: str,
    players: str,
    *,
    valid: bool,
) -> None:
    form = SettingsForm({**_QUERY, 'model': model, 'players': players})

    assert form.is_valid() is valid
