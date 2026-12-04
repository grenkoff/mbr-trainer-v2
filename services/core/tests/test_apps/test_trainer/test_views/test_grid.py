"""Tests of the grid of the solver's range as the page shows it."""

from typing import Final

import pytest

from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import Seat, Spot
from server.apps.trainer.logic.stacks import Table
from server.apps.trainer.views.grid import Grid

_TABLE: Final = Table(9, 150, 300, 60, (4500, 6000, 7500))
_EVERY: Final = range(169)


def _spot(
    seat: Seat,
    shover: tuple[int, ...],
    gains: tuple[float, ...],
) -> Spot:
    """Returns a spot whose solver plays every hand half the time, AKs dealt."""
    plays = tuple(0.5 for _ in _EVERY)
    decision = Decision((0,), plays, gains, 3.0)
    return Spot(_TABLE, seat, shover, 1, 'Ah Kh', decision)


@pytest.mark.parametrize(
    ('seat', 'shover', 'title'),
    [
        (Seat(0, 'open'), (), 'Диапазон пуша BTN — 50.0%'),
        (Seat(2, 'call'), (1,), 'Колл BB против пуша SB — 50.0%'),
        (
            Seat(2, 'overcall'),
            (0, 1),
            'Оверколл BB против пуша BTN и колла SB — 50.0%',
        ),
    ],
)
def test_range_is_titled_by_the_decision(
    seat: Seat,
    shover: tuple[int, ...],
    title: str,
) -> None:
    gains = tuple(3.0 for _ in _EVERY)

    assert Grid(_spot(seat, shover, gains)).facts().name == title


def test_grid_notes_overcalls() -> None:
    gains = tuple(3.0 for _ in _EVERY)
    spot = _spot(Seat(2, 'overcall'), (0, 1), gains)

    facts = Grid(spot).facts()

    assert facts.plays[0][0][2] == 'AA: оверколл 50%'


def test_grid_shades_hands_by_play_and_by_value() -> None:
    gains = (3.3, 2.9, 3.0, *(3.0 for _ in range(166)))

    facts = Grid(_spot(Seat(0, 'open'), (), gains)).facts()

    plays, shades = facts.plays[0], facts.gains[0]
    assert plays[0] == ('AA', 'bg-play/50', 'AA: пуш 50%', False)
    assert plays[1][3] is True
    assert shades[0][1:3] == ('bg-play', 'AA: +0.300 BI')
    assert shades[1][1] == 'bg-fold/40'
    assert shades[2][1] == 'bg-play/20'
