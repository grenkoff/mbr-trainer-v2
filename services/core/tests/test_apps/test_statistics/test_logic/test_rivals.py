"""Tests of the decisions of the opponents summed up against HRC."""

import datetime as dt
from typing import Final

from server.apps.statistics.logic.decisions import FOLD, OTHER, PLAY, Choice, Scored
from server.apps.statistics.logic.rivals import Line, Rivals, Tally

_HANDS: Final = range(169)
_GAINS: Final = tuple(3.5 if index == 1 else 3.0 for index in _HANDS)
_QUARTER: Final = tuple(0.25 for _ in _HANDS)
_CHOICE: Final = Choice((0,), _QUARTER, _GAINS, 3.25)
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_SUITED: Final = ('Ah', 'Kh')
_OPEN: Final = 'open'
_CALL: Final = 'call'
_ALL: Final = 'Все'
_BEST: Final = Tally(1, 1, 0.25, 0, 1, 0, 0)


def _decision(
    kind: str,
    answer: str,
    cards: tuple[str, ...] = (),
    depth: float = 9,
) -> Scored:
    """Returns a decision in the button, ace-king suited worth playing."""
    return Scored('BR1', _MOMENT, 6, 'BTN', kind, depth, answer, cards, _CHOICE)


def test_decisions_are_tallied_by_position() -> None:
    scored = (
        _decision(_OPEN, PLAY, _SUITED),
        _decision(_OPEN, FOLD),
        _decision(_OPEN, OTHER),
        _decision(_CALL, PLAY, ('7c', '2d')),
        _decision(_CALL, OTHER),
    )

    lines = Rivals(scored).positions()

    opened = Tally(2, 0.5, 0.25, 1 / 3, 1, 0, 0)
    called = Tally(1, 1, 0.25, 0.5, 1, 1, 0.25)
    assert lines == (
        Line(_OPEN, 'BTN', opened),
        Line(_OPEN, _ALL, opened),
        Line(_CALL, 'BTN', called),
        Line(_CALL, _ALL, called),
    )


def test_decisions_are_tallied_by_stack() -> None:
    scored = (
        _decision(_OPEN, PLAY, _SUITED, depth=4),
        _decision(_OPEN, PLAY, _SUITED, depth=15),
    )

    lines = Rivals(scored).depths()

    assert lines == (
        Line(_OPEN, '0-5bb', _BEST),
        Line(_OPEN, '15-20bb', _BEST),
        Line(_OPEN, _ALL, Tally(2, 1, 0.25, 0, 2, 0, 0)),
    )


def test_rows_without_a_push_or_fold_are_left_out() -> None:
    assert not Rivals((_decision(_CALL, OTHER),)).positions()


def test_overcalls_are_tallied_apart() -> None:
    lines = Rivals((_decision('overcall', PLAY, _SUITED),)).positions()

    assert [line.kind for line in lines] == ['overcall', 'overcall']


def test_piles_tally_as_the_decisions_in_them() -> None:
    rivals = Rivals((
        _decision(_OPEN, PLAY, _SUITED),
        _decision(_OPEN, FOLD, _SUITED, depth=10),
        _decision(_OPEN, OTHER, depth=4),
        _decision(_CALL, PLAY, ('7c', '2d')),
        _decision(_CALL, FOLD),
    ))

    piles = rivals.pooled()

    assert len(piles) == 3
    assert Rivals(piles).positions() == rivals.positions()
    assert Rivals(piles).depths() == rivals.depths()
