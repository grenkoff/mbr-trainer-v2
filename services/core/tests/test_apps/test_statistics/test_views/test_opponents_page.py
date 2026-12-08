"""Tests of the opponents read from histories and library and of their page."""

from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.tournaments import RivalTournaments
from tests.test_apps.test_statistics.solved import solve_shove, summed_up

_PAGE: Final = reverse('statistics:opponents')
_GRID: Final = 'title="99: 1"'


@pytest.fixture
def solved(db: None) -> None:
    """Uploads the hands of a tournament and solves its final-table hand."""
    solve_shove()
    summed_up()


@pytest.mark.usefixtures('solved')
def test_opponents_are_seen_and_scored() -> None:
    played = RivalTournaments(StoredTournaments(), StoredSolutions()).played()

    shown = [seen.showed() for one in played for seen in one.others if seen.cards]
    rivals = [one for tournament in played for one in tournament.rivals]
    told = sorted((one.kind, one.answer, one.cards) for one in rivals)
    assert shown == [('call',)]
    assert told == [
        ('call', 'fold', ()),
        ('call', 'play', ('9s', '9c')),
        ('open', 'fold', ()),
    ]


@pytest.mark.usefixtures('solved')
def test_opponents_page_shows_their_play(client: Client) -> None:
    response = client.get(_PAGE)

    page = ' '.join(response.content.decode().split())
    assert response.status_code == HTTPStatus.OK
    assert 'Префлоп оппонентов: Финальный стол' in page
    assert '<td>Колл пуша</td> <td>BB</td> <td>1</td> <td>100%</td>' in page
    assert _GRID in page


@pytest.mark.usefixtures('solved')
def test_opponents_page_filters_hands(client: Client) -> None:
    before = client.get(_PAGE, {'last': '2026-10-17'}).content.decode()
    shoves = client.get(_PAGE, {'kind': 'shove'}).content.decode()

    assert 'Раздач нет' in before
    assert _GRID not in shoves
    assert 'Нет вскрытых рук' in shoves
