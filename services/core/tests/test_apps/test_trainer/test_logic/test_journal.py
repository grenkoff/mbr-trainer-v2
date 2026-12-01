"""Tests of the record of Hero's answers."""

import datetime as dt
import operator
from typing import Final

from server.apps.trainer.logic.answers import Record
from server.apps.trainer.logic.journal import Curve, Journal, Line, Tally

_START: Final = dt.datetime(2026, 11, 30, 20, tzinfo=dt.UTC)
_TODAY: Final = dt.date(2026, 12, 1)
_CALL: Final = 'call'


def _record(
    minutes: int,
    players: int = 2,
    kind: str = 'open',
    cost: float = 0,
) -> Record:
    """Returns an answer some minutes after the start, right unless it cost."""
    return Record(
        answered_at=_START + dt.timedelta(minutes=minutes),
        players=players,
        position='SB',
        kind=kind,
        difficulty='natural',
        model='hrc',
        hand='AKs',
        correct=not cost,
        cost=cost,
        gap=0.1,
    )


def test_curve_holds_the_ratings_of_a_table_size() -> None:
    rated = [(_record(minute), 1500 + minute) for minute in range(31)]
    rated.append((_record(40, players=3), 1600))

    curve = Curve(rated, 2)

    expected = tuple(float(1500 + minute) for minute in range(31))
    assert curve.ratings() == expected
    assert curve.peak() == (1530,)
    assert not Curve(rated[:29], 2).peak()


def test_today_tells_answers_and_rating_move() -> None:
    rated = [
        (_record(0), 1510),
        (_record(300), 1520),
        (_record(310, cost=0.2), 1515),
        (_record(320, players=3), 1490),
    ]

    today = Journal(rated).today(_TODAY)

    assert today == Tally(3, 2, 0.2)
    assert Curve(rated, 2).change(_TODAY) == 5
    assert Curve(rated, 3).change(_TODAY) == -10


def test_answers_are_tallied_in_all_and_by_label() -> None:
    rated = [
        (_record(0), 1510),
        (_record(1, kind=_CALL, cost=0.25), 1500),
        (_record(2, kind=_CALL), 1505),
    ]
    journal = Journal(rated)

    kinds = journal.split(operator.attrgetter('kind'))

    assert journal.total() == Tally(3, 2, 0.25)
    assert [name for name, _ in kinds] == ['open', _CALL]
    assert dict(kinds)[_CALL] == Tally(2, 1, 0.25)


def test_latest_answers_come_newest_first() -> None:
    rated = [
        (_record(0), 1510),
        (_record(1, players=3), 1490),
        (_record(2), 1525),
    ]

    latest = Journal(rated).latest()

    assert [line.change for line in latest] == [15, -10, 10]
    assert latest[0] == Line(rated[2][0], 15)
