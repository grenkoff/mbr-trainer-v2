"""Tests of Hero's push/fold summed up by situation next to the opponents."""

from decimal import Decimal
from typing import Final

import attrs
import pytest

from server.apps.statistics.logic.charting import Spot
from server.apps.statistics.logic.leaks import Count, Leaks, Row, Tally, Worst

_THREE: Final = '3'
_BUTTON: Final = 'BTN'
_KEY: Final = (_THREE, 'SB')
_MINE: Final = Tally(
    decisions=10,
    plays=4,
    share=6,
    others=1,
    judged=10,
    mistakes=3,
    tight=2.5,
    loose=0.5,
)
_THEIRS: Final = Tally(decisions=20, plays=12, share=11, judged=4, loose=1)
_HANDS: Final = tuple(f'BR{index}' for index in range(7))
_SPOT: Final = Spot(
    hand='BR1',
    tournament='200000001',
    final=True,
    buyin=Decimal(1),
    hero=True,
    players=3,
    position='SB',
    leader=_BUTTON,
    kind='call',
    versus=_BUTTON,
    depth=12,
    answer='fold',
    best='play',
    cards='AKs',
    share=0.4,
    loss=1,
)


def _hero(key: tuple[str, ...], tally: Tally) -> Count:
    """Returns a count of Hero under a key."""
    return Count(hero=True, key=key, tally=tally)


def test_rows_pair_hero_and_the_opponents() -> None:
    theirs = Count(hero=False, key=_KEY, tally=_THEIRS)
    counts = (theirs, _hero(_KEY, _MINE))

    assert Leaks(counts).rows() == (Row(_KEY, _MINE, _THEIRS),)


def test_rows_go_from_the_costliest_for_hero() -> None:
    cheap = attrs.evolve(_MINE, tight=0.1)
    counts = (_hero(('2',), cheap), _hero((_THREE,), _MINE))

    keys = [row.key for row in Leaks(counts).rows()]

    assert keys == [(_THREE,), ('2',)]


def test_rows_hero_never_met_are_left_out() -> None:
    theirs = Count(hero=False, key=_KEY, tally=_THEIRS)

    assert not Leaks((theirs,)).rows()


def test_tally_tells_shares_of_play_and_loss() -> None:
    empty = Tally()

    assert (_MINE.played(), _MINE.equilibrium()) == (0.4, 0.6)
    assert _MINE.loss() == 3
    assert _MINE.each() == pytest.approx(0.3)
    assert (_THEIRS.loss(), _THEIRS.each()) == (1, 0.25)
    assert empty.played() == empty.equilibrium() == empty.each() == 0


def test_tallies_add_up() -> None:
    first = Tally(decisions=1, tight=1)

    summed = first + Tally(decisions=2, loose=2)

    assert summed == Tally(decisions=3, tight=1, loose=2)


def test_costliest_hands_join_their_situation() -> None:
    key = (_THREE, 'SB', _BUTTON, 'call', _BUTTON)
    spots = [attrs.evolve(_SPOT, hand=hand) for hand in _HANDS]
    spots.append(attrs.evolve(_SPOT, position='BB'))

    rows = Worst(spots).attached((Row(key, _MINE, _THEIRS),))

    hands = [spot.hand for spot in rows[0].worst]
    assert hands == list(_HANDS[:5])
