"""Tests of the listing of Hero's mistakes against HRC."""

import datetime as dt
from typing import Final, final

import attrs

from server.apps.statistics.logic.decisions import Choice, Scored
from server.apps.statistics.logic.mistakes import Query
from server.apps.statistics.logic.usecases.show_mistakes import (
    ShowMistake,
    ShowMistakes,
)

_START: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_HANDS: Final = range(169)


def _scored(minutes: int, fold: float, *, players: int = 3) -> Scored:
    """Returns Hero's fold of ace-king suited in the cutoff, its play worth 3.5."""
    gains = tuple(3.5 for _ in _HANDS)
    choice = Choice((0,), tuple(0.5 for _ in _HANDS), gains, fold)
    return Scored(
        hand=f'BR{minutes}',
        played_at=_START + dt.timedelta(minutes=minutes),
        players=players,
        position='CO',
        kind='open',
        depth=10,
        answer='fold',
        cards=('Ah', 'Kh'),
        choice=choice,
    )


@final
@attrs.define(slots=True, frozen=True)
class _Scored:
    """Decisions scored before."""

    decisions: tuple[Scored, ...]

    def scored(self) -> tuple[Scored, ...]:
        """Returns the decisions."""
        return self.decisions


_DECISIONS: Final = _Scored((
    _scored(1, 3.4),
    _scored(2, 3.0, players=4),
    _scored(3, 3.6),
))


def test_mistakes_come_the_costliest_first() -> None:
    sheet = ShowMistakes(_DECISIONS)(Query())

    assert [row.hand for row in sheet.rows] == ['BR2', 'BR1']
    assert (sheet.page, sheet.pages, sheet.total) == (1, 1, 2)


def test_every_decision_comes_the_newest_first() -> None:
    sheet = ShowMistakes(_DECISIONS)(Query(every=True, newest=True))

    assert [row.hand for row in sheet.rows] == ['BR3', 'BR2', 'BR1']


def test_filters_keep_the_table_size_asked_for() -> None:
    sheet = ShowMistakes(_DECISIONS)(Query(players=4, kind='open', position='CO'))

    assert [row.hand for row in sheet.rows] == ['BR2']


def test_decisions_come_a_hundred_a_page() -> None:
    decisions = tuple(_scored(minute, 3.0) for minute in range(150))
    many = _Scored(decisions)

    last = ShowMistakes(many)(Query(page=5))

    assert len(last.rows) == 50
    assert (last.page, last.pages) == (2, 2)


def test_one_hand_shows_its_decision() -> None:
    assert [one.hand for one in ShowMistake(_DECISIONS)('BR3')] == ['BR3']
    assert not ShowMistake(_DECISIONS)('BR9')
