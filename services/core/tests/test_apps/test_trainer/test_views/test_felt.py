"""Tests of the spot dealt at a table."""

from typing import Final

import pytest

from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import CALL, OPEN, Seat, Spot
from server.apps.trainer.logic.stacks import Table
from server.apps.trainer.views.felt import Felt, Place
from tests.test_apps.test_trainer.doubles import TABLE

_HANDS: Final = range(169)
_DECISION: Final = Decision(
    (0, 2),
    tuple(0.5 for _ in _HANDS),
    tuple(1.0 for _ in _HANDS),
    0.5,
)
_CALLED: Final = Spot(TABLE, Seat(2, CALL), (0,), 0, 'Kd Tc', _DECISION)
_HEADS_UP: Final = Spot(
    Table(9, 150, 300, 60, (4500, 6000)),
    Seat(0, OPEN),
    (),
    0,
    'Ah 2s',
    _DECISION,
)


def _places(spot: Spot) -> list[Place]:
    """Returns the seats of the spot around the felt."""
    return Felt(spot).facts()['places']


def test_seats_go_around_the_felt_from_hero() -> None:
    places = _places(_CALLED)

    assert [place['where'] for place in places] == [
        'row-start-1 col-start-1',
        'row-start-1 col-start-5',
        'row-start-3 col-start-3',
    ]
    assert [(place['position'], place['state']) for place in places] == [
        ('BTN', 'all-in'),
        ('SB', 'folded'),
        ('BB', 'hero'),
    ]


def test_seats_show_their_stacks_in_big_blinds() -> None:
    assert [place['depth'] for place in _places(_CALLED)] == [15, 20, 25]


def test_button_sits_at_the_button() -> None:
    assert [place['button'] for place in _places(_CALLED)] == [True, False, False]


def test_small_blind_holds_the_button_heads_up() -> None:
    places = _places(_HEADS_UP)

    assert [place['button'] for place in places] == [True, False]
    assert [place['state'] for place in places] == ['hero', '']


@pytest.mark.parametrize(
    ('spot', 'pot'),
    [
        (_CALLED, '16.9 bb'),
        (_HEADS_UP, '1.9 bb'),
    ],
)
def test_pot_counts_antes_blinds_and_shoves(spot: Spot, pot: str) -> None:
    assert Felt(spot).facts()['pot'] == pot


def test_cards_show_the_colours_of_suits() -> None:
    hole = Felt(_CALLED).facts()['hole']

    assert hole == [('K', '♦', 'text-diamond'), ('10', '♣', 'text-club')]
