"""Tests of the scoring of overcalls after a shove and a call against HRC."""

import datetime as dt
from typing import Final

import pytest

from server.apps.statistics.logic.decisions import Choice, Plan, Scored, Table
from server.apps.statistics.logic.preflop import Move
from server.apps.statistics.logic.scoring import Scoring
from tests.test_apps.test_statistics import moves

_HALF: Final = tuple(0.5 for _ in range(169))
_CALLS: Final = (Choice((0, 1), _HALF, _HALF, 0.25),)
_CHOICES: Final = (*_CALLS, Choice((0, 1, 2), _HALF, _HALF, 0.25))
_PLAN: Final = Plan((0, 1, 2), _CHOICES, forced=False)
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_SHOVED: Final = moves.villain(moves.RAISE, all_in=True)
_CALLED: Final = moves.other(moves.CALL)
_RESHOVED: Final = Move('v2', moves.RAISE, all_in=True)
_OVERCALL: Final = moves.hero(moves.CALL)


def _scored(
    *played: Move,
    plan: Plan = _PLAN,
    stacks: tuple[int, ...] = (3000, 9000, 4500),
) -> tuple[Scored, ...]:
    """Scores a hand of three players, Hero in the big blind with ace-king suited."""
    seats = tuple(zip(('v1', 'v2', 'Hero'), stacks, strict=True))
    table = Table('BR1', _MOMENT, 300, seats, played, ('Ah', 'Kh'))
    return Scoring(table, plan).scored()


@pytest.mark.parametrize(
    ('verb', 'answer'),
    [(moves.CALL, 'play'), (moves.FOLD, 'fold')],
)
def test_answer_to_a_shove_and_a_call(verb: str, answer: str) -> None:
    overcall = _scored(_SHOVED, _CALLED, moves.hero(verb))[0]

    assert (overcall.kind, overcall.position) == ('overcall', 'BB')
    assert (overcall.answer, overcall.choice.key) == (answer, (0, 1, 2))


@pytest.mark.parametrize('stacks', [(3000, 9000, 4500), (9000, 3000, 4500)])
def test_depth_is_capped_by_the_deeper_rival(stacks: tuple[int, ...]) -> None:
    overcall = _scored(_SHOVED, _CALLED, _OVERCALL, stacks=stacks)[0]

    assert overcall.depth == 15
    assert not _scored(_SHOVED, _CALLED, _OVERCALL, stacks=(3000, 9000, 6001))


def test_overcall_without_a_decision_is_skipped() -> None:
    plan = Plan(_PLAN.seats, _CALLS, forced=False)

    assert not _scored(_SHOVED, _CALLED, _OVERCALL, plan=plan)


@pytest.mark.parametrize(
    'before',
    [
        (_SHOVED, _RESHOVED),
        (moves.villain(moves.CALL), _RESHOVED),
        (_SHOVED, _CALLED, _CALLED),
    ],
)
def test_raises_and_limps_are_not_overcalls(before: tuple[Move, ...]) -> None:
    assert not _scored(*before, _OVERCALL)
