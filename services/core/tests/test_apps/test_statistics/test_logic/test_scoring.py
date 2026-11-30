"""Tests of the scoring of Hero's push/fold decisions against HRC."""

import datetime as dt
from typing import Final

import pytest

from server.apps.statistics.logic.decisions import Choice, Plan, Scored, Table
from server.apps.statistics.logic.preflop import Move
from server.apps.statistics.logic.scoring import Scoring
from tests.test_apps.test_statistics import moves

_KEYS: Final = (
    (0,),
    (1,),
    (2,),
    (0, 1),
    (0, 2),
    (1, 2),
)
_HANDS: Final = range(169)
_GAINS: Final = tuple(3.5 if index == 1 else 3.0 for index in _HANDS)
_HALF: Final = tuple(0.5 for _ in _HANDS)
_CHOICES: Final = tuple(Choice(key, _HALF, _GAINS, 3.2) for key in _KEYS)
_PLAN: Final = Plan((0, 1, 2), _CHOICES, forced=False)
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_FOLDED: Final = moves.villain(moves.FOLD)
_SHOVED: Final = moves.villain(moves.RAISE, all_in=True)


def _scored(*played: Move, plan: Plan = _PLAN, hero: int = 6000) -> tuple[Scored, ...]:
    """Scores a hand of three players, Hero in the small blind with ace-king suited."""
    seats = (('v1', 9000), ('Hero', hero), ('v2', 3000))
    table = Table('BR1', _MOMENT, 300, seats, played, ('Ah', 'Kh'))
    return Scoring(table, plan).scored()


def test_open_shove_and_fold_are_scored() -> None:
    shove = _scored(_FOLDED, moves.hero(moves.RAISE, all_in=True))[0]

    assert (shove.kind, shove.position, shove.depth) == ('open', 'SB', 10)
    assert shove.choice.key == (1,)
    assert (shove.label(), shove.best()) == ('AKs', 'play')
    assert shove.loss() == 0


def test_fold_of_a_hand_to_play_loses_the_gap() -> None:
    fold = _scored(_FOLDED, moves.hero(moves.FOLD))[0]

    assert fold.loss() == pytest.approx(0.3)
    assert fold.share() == pytest.approx(0.5)


def test_call_or_fold_facing_one_shove_is_scored() -> None:
    call = _scored(_SHOVED, moves.hero(moves.CALL))[0]

    assert (call.kind, call.answer) == ('call', 'play')
    assert call.choice.key == (0, 1)
    assert call.depth == 20


@pytest.mark.parametrize(
    'played',
    [
        (_FOLDED, moves.hero(moves.CALL)),
        (_FOLDED, moves.hero(moves.RAISE)),
        (moves.villain(moves.RAISE), moves.hero(moves.FOLD)),
        (_SHOVED, moves.other(moves.CALL)),
    ],
)
def test_limps_raises_and_other_lines_are_skipped(played: tuple[Move, ...]) -> None:
    assert not _scored(*played)


def test_deep_forced_and_blind_spots_are_skipped() -> None:
    forced = Plan(_PLAN.seats, _PLAN.choices, forced=True)
    seats = (('v1', 9000), ('Hero', 6000), ('v2', 3000))
    played = (_FOLDED, moves.hero(moves.FOLD))
    blind = Table('BR1', _MOMENT, 300, seats, played, ())

    assert not _scored(_SHOVED, moves.hero(moves.CALL), hero=6301)
    assert not _scored(_FOLDED, moves.hero(moves.FOLD), plan=forced)
    assert not Scoring(blind, _PLAN).scored()


def test_solver_seats_lead_to_its_choice() -> None:
    plan = Plan((2, 0, 1), _PLAN.choices, forced=False)

    scored = _scored(_FOLDED, moves.hero(moves.FOLD), plan=plan)

    assert scored[0].choice.key == (2,)
