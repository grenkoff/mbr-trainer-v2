"""Tests of the push/fold decisions of every player charted with chip EV."""

from decimal import Decimal

import pytest

from server.apps.statistics.logic.charting import Charted, Spot
from tests.test_apps.test_statistics import moves
from tests.test_apps.test_statistics.charted import CALLED, PLAN, SHOVED, deal


def _charted() -> tuple[Spot, ...]:
    """Returns the spots of a shove of v1 that Hero folds to and v2 calls."""
    return Charted(deal(*CALLED), (PLAN,)).spots()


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

    spots = Charted(deal(*played), (PLAN,)).spots()

    assert [(spot.answer, spot.loss) for spot in spots if spot.hero] == [('other', 0)]


def test_tables_with_a_stack_of_20_bb_or_less_are_due() -> None:
    assert deal(big_blind=150).due()
    assert not deal(big_blind=149).due()


def test_unsolved_tables_have_no_spots() -> None:
    played = (SHOVED, moves.hero(moves.FOLD), moves.other(moves.FOLD))

    assert not Charted(deal(*played), ()).spots()
