"""Tests of the push/fold decisions of every player charted with chip EV."""

import datetime as dt
from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.logic.charting import Charted, Deal, Spot
from server.apps.statistics.logic.decisions import Choice, Plan, Table
from server.apps.statistics.logic.preflop import Move
from tests.test_apps.test_statistics import moves

_CLASSES: Final = range(169)
_KEYS: Final = ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2))
_GAINS: Final = tuple(3.5 if index == 1 else 3.0 for index in _CLASSES)
_HALF: Final = tuple(0.5 for _ in _CLASSES)
_PLAN: Final = Plan(
    (0, 1, 2),
    tuple(Choice(key, _HALF, _GAINS, 3.2) for key in _KEYS),
    forced=False,
)
_MOMENT: Final = dt.datetime(2026, 10, 18, 20, tzinfo=dt.UTC)
_SHOVED: Final = moves.villain(moves.RAISE, all_in=True)


def _deal(*played: Move, big_blind: int = 300) -> Deal:
    """Returns a final-table hand of three: v1 on the button, Hero and v2 behind."""
    seats = (('v1', 9000), ('Hero', 6000), ('v2', 3000))
    return Deal(
        tournament='200000001',
        final=True,
        buyin=Decimal(25),
        small_blind=big_blind // 2,
        ante=0,
        table=Table('BR1', _MOMENT, big_blind, seats, played, ()),
        cards=(('Hero', ('Ah', 'Kh')), ('v2', ('Qs', 'Qd'))),
    )


def _charted() -> tuple[Spot, ...]:
    """Returns the spots of a shove of v1 that Hero folds to and v2 calls."""
    played = (_SHOVED, moves.hero(moves.FOLD), moves.other(moves.CALL))
    return Charted(_deal(*played), (_PLAN,)).spots()


def test_every_player_facing_push_fold_is_charted() -> None:
    situations = [
        (spot.position, spot.kind, spot.versus, spot.leader, spot.depth, spot.answer)
        for spot in _charted()
    ]

    assert situations == [
        ('BTN', 'open', '', 'BTN', 20, 'play'),
        ('SB', 'call', 'BTN', 'BTN', 20, 'fold'),
        ('BB', 'call', 'BTN', 'BTN', 10, 'play'),
    ]


def test_known_cards_tell_the_best_answer_and_the_chips_lost() -> None:
    judged = [(spot.hero, spot.cards, spot.best) for spot in _charted()]

    assert judged == [(False, '', ''), (True, 'AKs', 'play'), (False, 'QQ', 'fold')]
    assert [spot.loss for spot in _charted()] == pytest.approx([0, 0.3, 0.2])


def test_spot_keeps_its_hand_stage_buyin_table_and_share() -> None:
    spot = _charted()[1]

    assert (spot.hand, spot.tournament, spot.final, spot.buyin) == (
        'BR1',
        '200000001',
        True,
        Decimal(25),
    )
    assert (spot.players, spot.share) == (3, pytest.approx(0.5))


def test_limp_is_charted_without_a_loss() -> None:
    played = (moves.villain(moves.FOLD), moves.hero(moves.CALL))

    spots = Charted(_deal(*played), (_PLAN,)).spots()

    assert [(spot.answer, spot.loss) for spot in spots if spot.hero] == [('other', 0)]


def test_tables_with_a_stack_of_20_bb_or_less_are_due() -> None:
    assert _deal(big_blind=150).due()
    assert not _deal(big_blind=149).due()


def test_unsolved_tables_have_no_spots() -> None:
    played = (_SHOVED, moves.hero(moves.FOLD), moves.other(moves.FOLD))

    assert not Charted(_deal(*played), ()).spots()
