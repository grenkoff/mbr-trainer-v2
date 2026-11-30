"""Tests of the scoring of the decisions of any player and of the ones judged."""

import datetime as dt
from typing import Final

from server.apps.statistics.logic.decisions import Choice, Plan, Scored, Table
from server.apps.statistics.logic.preflop import HERO, Move
from server.apps.statistics.logic.scoring import Scoring
from tests.test_apps.test_statistics import moves

_HANDS: Final = range(169)
_EVEN: Final = tuple(0.5 for _ in _HANDS)
_GAINS: Final = tuple(3.0 for _ in _HANDS)
_KEYS: Final = ((1,), (0, 2))
_CHOICES: Final = tuple(Choice(key, _EVEN, _GAINS, 3.2) for key in _KEYS)
_PLAN: Final = Plan((0, 1, 2), _CHOICES, forced=False)
_SEATS: Final = (('v1', 9000), (HERO, 6000), ('v2', 3000))
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_FOLDED: Final = moves.villain(moves.FOLD)
_SHOVED: Final = moves.villain(moves.RAISE, all_in=True)
_CARDS: Final = ('Ah', 'Kh')


def _scored(
    *played: Move,
    cards: tuple[str, ...] = (),
    player: str = HERO,
) -> tuple[Scored, ...]:
    """Scores a decision of a player in a hand of three, Hero in the small blind."""
    table = Table('BR1', _MOMENT, 300, _SEATS, played, cards)
    return Scoring(table, _PLAN, player=player).scored()


def test_villain_call_is_scored_without_his_cards() -> None:
    played = (_SHOVED, moves.hero(moves.FOLD), moves.other(moves.CALL))

    call = _scored(*played, player='v2')[:1]

    assert [(one.kind, one.answer) for one in call] == [('call', 'play')]
    assert [one.choice.key for one in call] == [(0, 2)]
    assert [one.position for one in call] == ['BB']


def test_only_play_or_fold_with_cards_is_judged() -> None:
    limp = _scored(_FOLDED, moves.hero(moves.CALL), cards=_CARDS)
    blind = _scored(_FOLDED, moves.hero(moves.FOLD))
    fold = _scored(_FOLDED, moves.hero(moves.FOLD), cards=_CARDS)

    judged = [one.judged() for one in (*limp, *blind, *fold)]

    assert judged == [False, False, True]
