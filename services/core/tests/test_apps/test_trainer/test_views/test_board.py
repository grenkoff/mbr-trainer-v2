"""Tests of the board of ratings and totals of the answers."""

import datetime as dt
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.trainer.infra.answers import StoredAnswers
from server.apps.trainer.logic.answers import Record

_START: Final = dt.datetime(2026, 11, 9, 18, 22, tzinfo=dt.UTC)


def _kept(minutes: int, players: int, cost: float, rating: float) -> None:
    """Keeps an answer given some minutes after the start."""
    record = Record(
        answered_at=_START + dt.timedelta(minutes=minutes),
        players=players,
        position='CO',
        kind='open',
        difficulty='natural',
        model='hrc',
        hand='J7o',
        correct=not cost,
        cost=cost,
        gap=0.0329,
    )
    StoredAnswers().keep(record, rating)


@pytest.mark.django_db
def test_board_holds_table_sizes_and_totals() -> None:
    _kept(1, 4, 0, 1520)
    _kept(2, 4, 0.05, 1497)
    _kept(3, 2, 0, 1520)

    board = StoredAnswers().board()

    standings = board.standings
    ratings = [(players, round(standing.rating)) for players, standing in standings]
    assert ratings == [(2, 1520), (4, 1497)]
    assert (board.answers, board.right) == (3, 2)
    assert board.loss == pytest.approx(0.05)


@pytest.mark.django_db
def test_page_lists_ratings_by_table_size(client: Client) -> None:
    _kept(1, 4, 0, 1520)
    _kept(2, 4, 0.05, 1497)

    response = client.get(reverse('trainer:trainer'))

    page = ' '.join(response.content.decode().split())

    assert '<td>4</td> <td>1497?</td> <td>2</td>' in page
    assert 'Ответов: 2 · верно: 50% · потеря: 0.05 BI' in page
