"""Tests of the spot dealt at a table."""

import re
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import CALL, OPEN, Seat, Spot
from server.apps.trainer.logic.stacks import Table
from server.apps.trainer.views.felt import Felt
from server.apps.trainer.views.forms import DEFAULTS
from tests.test_apps.test_trainer.doubles import TABLE

_HANDS: Final = range(169)
_MARKS: Final = re.compile(r'покрываете|покрывает вас')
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


def _seat(
    place: tuple[str, str],
    stack: tuple[str, str],
    state: str,
    cover: str,
    *,
    button: bool,
) -> dict[str, object]:
    """Returns a seat at the felt as the felt lays it out."""
    where, position = place
    return {
        'where': where,
        'position': position,
        'stack': _amount(*stack),
        'state': state,
        'cover': cover,
        'button': button,
    }


def _amount(bb: str, chips: str) -> dict[str, str]:
    """Returns an amount on the felt in big blinds and in chips."""
    return {'bb': bb, 'chips': chips}


def test_seats_go_around_the_felt_from_hero() -> None:
    assert Felt(_CALLED).facts()['places'] == [
        _seat(
            ('row-start-1 col-start-1', 'BTN'),
            ('15.0 bb', '4 500'),
            'all-in',
            'покрываете',
            button=True,
        ),
        _seat(
            ('row-start-1 col-start-5', 'SB'),
            ('20.0 bb', '6 000'),
            'folded',
            'покрываете',
            button=False,
        ),
        _seat(
            ('row-start-3 col-start-3', 'BB'),
            ('25.0 bb', '7 500'),
            'hero',
            '',
            button=False,
        ),
    ]


def test_small_blind_holds_the_button_heads_up() -> None:
    assert Felt(_HEADS_UP).facts()['places'] == [
        _seat(
            ('row-start-3 col-start-3', 'SB'),
            ('15.0 bb', '4 500'),
            'hero',
            '',
            button=True,
        ),
        _seat(
            ('row-start-1 col-start-3', 'BB'),
            ('20.0 bb', '6 000'),
            '',
            'покрывает вас',
            button=False,
        ),
    ]


@pytest.mark.parametrize(
    ('spot', 'pot'),
    [
        (_CALLED, ('16.9 bb', '5 070')),
        (_HEADS_UP, ('1.9 bb', '570')),
    ],
)
def test_pot_counts_antes_blinds_and_shoves(
    spot: Spot,
    pot: tuple[str, str],
) -> None:
    assert Felt(spot).facts()['pot'] == _amount(*pot)


def test_cards_show_the_colours_of_suits() -> None:
    hole = Felt(_CALLED).facts()['hole']

    assert hole == [('K', '♦', 'text-diamond'), ('10', '♣', 'text-club')]


@pytest.mark.django_db
def test_covers_are_marked_unless_unchecked(client: Client) -> None:
    page = reverse('trainer:trainer')
    plain = {key: shown for key, shown in DEFAULTS.items() if key != 'covers'}

    assert _MARKS.search(client.get(page).content.decode())
    assert not _MARKS.search(client.get(page, plain).content.decode())
