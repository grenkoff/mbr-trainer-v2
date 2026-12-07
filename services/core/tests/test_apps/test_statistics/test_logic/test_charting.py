"""Tests of the push/fold decisions of every player charted with chip EV."""

from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.logic.charting import Charted, Spot
from tests.test_apps.test_statistics import moves
from tests.test_apps.test_statistics.charted import CALLED, PLAN, SHOVED, deal

_BUTTON: Final = 'BTN'


def _charted() -> tuple[Spot, ...]:
    """Returns the spots of a shove of v1 that Hero folds to and v2 calls."""
    return Charted(deal(*CALLED), (PLAN,)).spots()


def test_every_player_facing_push_fold_counts() -> None:
    spots = _charted()

    assert [(spot.position, spot.kind, spot.versus) for spot in spots] == [
        (_BUTTON, 'open', ''),
        ('SB', 'call', _BUTTON),
        ('BB', 'call', _BUTTON),
    ]
    assert [(spot.leader, spot.depth, spot.answer) for spot in spots] == [
        (_BUTTON, 20, 'play'),
        (_BUTTON, 20, 'fold'),
        (_BUTTON, 10, 'play'),
    ]


def test_known_cards_tell_the_chips_lost() -> None:
    spots = _charted()

    assert [spot.hero for spot in spots] == [False, True, False]
    assert [spot.cards for spot in spots] == ['', 'AKs', 'QQ']
    assert [spot.best for spot in spots] == ['', 'play', 'fold']
    assert [spot.loss for spot in spots] == pytest.approx([0, 0.3, 0.2])


def test_spot_keeps_its_hand_and_table() -> None:
    spot = _charted()[1]

    assert (spot.hand, spot.tournament, spot.final) == ('BR1', '200000001', True)
    assert (spot.buyin, spot.players) == (Decimal(25), 3)
    assert spot.share == pytest.approx(0.5)


def test_limp_is_charted_without_a_loss() -> None:
    played = (moves.villain(moves.FOLD), moves.hero(moves.CALL))

    spots = Charted(deal(*played), (PLAN,)).spots()

    mine = [spot for spot in spots if spot.hero]
    assert (mine[0].answer, mine[0].loss) == ('other', 0)


def test_short_tables_are_due() -> None:
    assert deal(big_blind=150).due()
    assert not deal(big_blind=149).due()


def test_unsolved_tables_have_no_spots() -> None:
    played = (SHOVED, moves.hero(moves.FOLD), moves.other(moves.FOLD))

    assert not Charted(deal(*played), ()).spots()
