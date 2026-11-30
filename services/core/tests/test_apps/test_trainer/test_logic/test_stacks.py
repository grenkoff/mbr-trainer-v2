"""Tests of the random stacks of a final table."""

from collections.abc import Sequence
from typing import Final, final

import attrs
import pytest

from server.apps.trainer.logic import stacks

_LEVELS: Final = (
    (9, 150, 300, 60),
    (13, 500, 1000, 200),
    (7, 75, 150, 30),
    (20, 375, 750, 150),
    (5, 50, 100, 20),
)


@final
@attrs.define(slots=True)
class _Scripted:
    """Chance that picks levels by their place and gives the shares written down."""

    picks: list[int]
    shares: list[float]
    asked: list[tuple[float, float]] = attrs.Factory(list)

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Returns the option at the next place, the last one for good."""
        place = self.picks.pop(0) if len(self.picks) > 1 else self.picks[0]
        return options[place]

    def gammavariate(self, alpha: float, beta: float) -> float:
        """Writes down what was asked and returns the next share."""
        self.asked.append((alpha, beta))
        return self.shares.pop(0)

    def dealt(self, players: int, depth: float) -> stacks.Table:
        """Deals stacks of the players with Hero in the first seat."""
        return stacks.RandomStacks(self, _LEVELS).deal(players, 0, depth)


def test_stacks_add_up_to_the_chips_of_the_table() -> None:
    chance = _Scripted([0], [1, 2, 4])

    table = stacks.RandomStacks(chance, _LEVELS).deal(4, 2, 12)

    assert table == stacks.Table(9, 150, 300, 60, (2058, 4114, 3600, 8228))
    assert chance.asked == [(1.6, 1.0)] * 3


def test_level_with_an_unrealistic_average_is_skipped() -> None:
    table = _Scripted([1, 0], [1] * 5).dealt(6, 12)

    assert table.big_blind == 300


@pytest.mark.parametrize(('place', 'big_blind'), [(3, 750), (4, 100)])
def test_levels_on_the_edges_of_the_average_are_dealt(
    place: int,
    big_blind: int,
) -> None:
    assert _Scripted([place], [1] * 5).dealt(6, 12).big_blind == big_blind


@pytest.mark.parametrize('shares', [[1000, 1, 1, 1, 1], [5, 1, 1, 1, 1]])
def test_others_too_short_or_too_deep_are_dealt_again(shares: list[float]) -> None:
    table = _Scripted([2], [*shares[:3], 1, 1, 1]).dealt(4, 2)

    assert table.stacks == (300, 5900, 5900, 5900)


@pytest.mark.parametrize(
    ('place', 'depth', 'shares', 'dealt'),
    [
        (2, 2, [10500, 6975, 225], (300, 10500, 6975, 225)),
        (0, 1.5, [1], (450, 17550)),
        (0, 58.5, [1], (17550, 450)),
    ],
)
def test_stacks_on_the_edges_are_dealt(
    place: int,
    depth: float,
    shares: list[float],
    dealt: tuple[int, ...],
) -> None:
    table = _Scripted([place], shares).dealt(len(dealt), depth)

    assert table.stacks == dealt


@pytest.mark.parametrize('depth', [1, 59])
def test_stacks_that_cannot_fit_are_refused(depth: float) -> None:
    with pytest.raises(stacks.UnfitStacksError):
        _Scripted([0], [1]).dealt(2, depth)
