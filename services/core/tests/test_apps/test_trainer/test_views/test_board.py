"""Tests of the board of ratings and totals of the answers."""

import datetime as dt
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.trainer.infra.answers import RatedAnswers, StoredAnswers
from server.apps.trainer.logic.answers import Record

_TRAINER: Final = reverse('trainer:trainer')
_START: Final = dt.datetime(2026, 11, 9, 18, 22, tzinfo=dt.UTC)


def _kept(
    minutes: int,
    players: int,
    cost: float,
    rating: float,
    kind: str = 'open',
) -> None:
    """Keeps an answer of a kind given some minutes after the start."""
    record = Record(
        answered_at=_START + dt.timedelta(minutes=minutes),
        players=players,
        position='CO',
        kind=kind,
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

    response = client.get(_TRAINER)

    page = ' '.join(response.content.decode().split())

    assert '<td>4</td> <td>1497?</td> <td>2</td>' in page
    assert 'Ответов: 2 · верно: 50% · потеря: 0.05 BI' in page


@pytest.mark.django_db
def test_page_shows_the_record_of_the_answers(client: Client) -> None:
    _kept(1, 4, 0, 1520)
    _kept(2, 4, 0.05, 1497)

    response = client.get(_TRAINER)

    page = ' '.join(response.content.decode().split())
    assert '<polyline' in page
    assert '<td>Пуш</td> <td>2</td> <td>50%</td> <td>0.05</td> <td>25.0</td>' in page
    assert '<td>✘</td> <td>J7o</td> <td>4p CO, пуш</td> <td>-23</td>' in page


@pytest.mark.django_db
def test_page_names_overcalls(client: Client) -> None:
    _kept(1, 4, 0, 1520, 'overcall')

    response = client.get(_TRAINER)

    page = ' '.join(response.content.decode().split())
    assert '<td>Оверколл</td> <td>1</td> <td>100%</td>' in page
    assert '<td>J7o</td> <td>4p CO, оверколл</td>' in page


@pytest.mark.django_db
def test_reset_needs_a_confirmation(client: Client) -> None:
    _kept(1, 4, 0, 1520)
    url = reverse('trainer:clear')

    client.post(url)
    left = len(RatedAnswers().rated())
    response = client.post(url, {'confirm': 'on'})

    assert left == 1
    assert response['Location'] == _TRAINER
    assert not RatedAnswers().rated()
