"""Tests of the scoring of Hero's push/fold decisions against HRC."""

import datetime as dt
from typing import Final

import pytest

from server.apps.statistics.logic.decisions import Choice, Plan, Table
from server.apps.statistics.logic.preflop import Move
from server.apps.statistics.logic.scoring import Scoring
from tests.test_apps.test_statistics import moves

_KEYS: Final = ((0,), (1,), (0, 1), (0, 2), (1, 2))
_SUITED: Final = 1
_GAINS: Final = tuple(3.5 if index == _SUITED else 3.0 for index in range(169))
_PLAN: Final = Plan(
    seats=(0, 1, 2),
    choices=tuple(Choice(key, (0.5,) * 169, _GAINS, 3.2) for key in _KEYS),
    forced=False,
)


def _table(*played: Move, hero: int = 6000) -> Table:
    """Returns a hand of three players, Hero in the small blind with ace-king suited."""
    seats = (('v1', 9000), ('Hero', hero), ('v2', 3000))
    moment = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
    return Table('BR1', moment, 300, seats, played, ('Ah', 'Kh'))


def test_open_shove_and_fold_are_scored() -> None:
    shoved = Scoring(_table(moves.villain(moves.FOLD), moves.hero(moves.RAISE, all_in=True)), _PLAN)
    folded = Scoring(_table(moves.villain(moves.FOLD), moves.hero(moves.FOLD)), _PLAN)

    shove, = shoved.scored()
    fold, = folded.scored()

    assert (shove.kind, shove.position, shove.depth, shove.choice.key) == ('open', 'SB', 10, (1,))
    assert (shove.label(), shove.best(), shove.loss()) == ('AKs', 'play', 0)
    assert fold.loss() == pytest.approx(0.3)
    assert fold.share() == pytest.approx(0.5)


def test_call_or_fold_facing_one_shove_is_scored() -> None:
    scoring = Scoring(_table(moves.villain(moves.RAISE, all_in=True), moves.hero(moves.CALL)), _PLAN)

    call, = scoring.scored()

    assert (call.kind, call.answer, call.choice.key, call.depth) == ('call', 'play', (0, 1), 20)


@pytest.mark.parametrize(
    'played',
    [
        (moves.villain(moves.FOLD), moves.hero(moves.CALL)),
        (moves.villain(moves.FOLD), moves.hero(moves.RAISE)),
        (moves.villain(moves.RAISE), moves.hero(moves.FOLD)),
        (moves.villain(moves.RAISE, all_in=True), moves.other(moves.CALL)),
    ],
)
def test_limps_small_raises_and_other_lines_are_not_scored(played: tuple[Move, ...]) -> None:
    assert not Scoring(_table(*played), _PLAN).scored()


def test_deep_forced_or_blind_spots_are_not_scored() -> None:
    played = (moves.villain(moves.FOLD), moves.hero(moves.FOLD))
    called = (moves.villain(moves.RAISE, all_in=True), moves.hero(moves.CALL))
    deep = _table(*called, hero=6301)
    forced = Plan(_PLAN.seats, _PLAN.choices, forced=True)
    blind = Table('BR1', deep.played_at, 300, deep.seats, played, ())

    assert not Scoring(deep, _PLAN).scored()
    assert not Scoring(_table(*played), forced).scored()
    assert not Scoring(blind, _PLAN).scored()


def test_solver_seats_lead_to_its_choice() -> None:
    plan = Plan((2, 0, 1), _PLAN.choices, forced=False)

    scored, = Scoring(_table(moves.villain(moves.FOLD), moves.hero(moves.FOLD)), plan).scored()

    assert scored.choice.key == (2,)
