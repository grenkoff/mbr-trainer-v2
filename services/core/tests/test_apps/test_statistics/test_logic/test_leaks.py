"""Tests of Hero's push/fold summed up by situation next to the opponents."""

from decimal import Decimal
from typing import Final

import attrs
import pytest

from server.apps.statistics.logic.charting import Spot
from server.apps.statistics.logic.leaks import Count, Leaks, Row, Tally, Worst

_KEY: Final = ('3', 'SB')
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
_SPOT: Final = Spot(
    hand='BR1',
    tournament='200000001',
    final=True,
    buyin=Decimal(1),
    hero=True,
    players=3,
    position='SB',
    leader='BTN',
    kind='call',
    versus='BTN',
    depth=12,
    answer='fold',
    best='play',
    cards='AKs',
    share=0.4,
    loss=1,
)


def test_rows_put_hero_next_to_the_opponents_of_the_same_situation() -> None:
    counts = (Count(False, _KEY, _THEIRS), Count(True, _KEY, _MINE))

    assert Leaks(counts).rows() == (Row(_KEY, _MINE, _THEIRS),)


def test_rows_go_from_the_costliest_for_hero() -> None:
    cheap = attrs.evolve(_MINE, tight=0.1)
    counts = (Count(True, ('2',), cheap), Count(True, ('3',), _MINE))

    assert [row.key for row in Leaks(counts).rows()] == [('3',), ('2',)]


def test_situations_only_the_opponents_met_are_left_out() -> None:
    assert not Leaks((Count(False, _KEY, _THEIRS),)).rows()


def test_tally_tells_shares_of_play_and_the_loss() -> None:
    assert (_MINE.played(), _MINE.equilibrium()) == (0.4, 0.6)
    assert (_MINE.loss(), _MINE.each()) == (3, pytest.approx(0.3))
    assert (_THEIRS.loss(), _THEIRS.each()) == (1, 0.25)


def test_empty_tally_has_no_shares() -> None:
    empty = Tally()

    assert (empty.played(), empty.equilibrium(), empty.each()) == (0, 0, 0)


def test_tallies_add_up() -> None:
    assert Tally(decisions=1, tight=1) + Tally(decisions=2, loose=2) == Tally(
        decisions=3,
        tight=1,
        loose=2,
    )


def test_costliest_hands_of_hero_join_the_row_of_their_situation() -> None:
    key = ('3', 'SB', 'BTN', 'call', 'BTN')
    spots = tuple(attrs.evolve(_SPOT, hand=f'BR{index}') for index in range(7))
    other = attrs.evolve(_SPOT, position='BB')

    rows = Worst((*spots, other)).attached((Row(key, _MINE, _THEIRS),))

    assert [spot.hand for spot in rows[0].worst] == ['BR0', 'BR1', 'BR2', 'BR3', 'BR4']
