"""Tests of Hero's answers kept in the database."""

import datetime as dt
from typing import Final

import pytest

from server.apps.trainer.infra.answers import RatedAnswers, StoredAnswers
from server.apps.trainer.logic.answers import Record
from server.apps.trainer.logic.rating import Standing

_START: Final = dt.datetime(2026, 11, 9, 18, 22, tzinfo=dt.UTC)


def _record(minutes: int, players: int) -> Record:
    """Returns an answer given some minutes after the start."""
    return Record(
        answered_at=_START + dt.timedelta(minutes=minutes),
        players=players,
        position='CO',
        kind='open',
        difficulty='natural',
        model='hrc',
        hand='J7o',
        correct=True,
        cost=0,
        gap=0.0329,
    )


@pytest.mark.django_db
def test_no_answers_stand_at_the_start() -> None:
    assert StoredAnswers().standing(4) == Standing()


@pytest.mark.django_db
def test_answers_come_rated_until_cleared() -> None:
    StoredAnswers().keep(_record(2, 4), 1540)
    StoredAnswers().keep(_record(1, 4), 1520)

    rated = RatedAnswers().rated()
    RatedAnswers().clear()

    assert [rating for _, rating in rated] == [1520, 1540]
    assert not RatedAnswers().rated()


@pytest.mark.django_db
def test_standing_is_the_latest_rating() -> None:
    answers = StoredAnswers()
    answers.keep(_record(2, 4), 1540)
    answers.keep(_record(1, 4), 1520)
    answers.keep(_record(3, 3), 1480)

    assert answers.standing(4) == Standing(1540, 2)
    assert answers.standing(3) == Standing(1480, 1)
