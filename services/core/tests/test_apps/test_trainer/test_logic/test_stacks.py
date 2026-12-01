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
_EVEN: Final = (1, 1, 1, 1, 1)


@final
@attrs.define(slots=True)
class _Scripted:
    """Chance that picks levels by their place and gives the shares written down."""

    picks: list[int]
    shares: list[float]
    asked: list[tuple[float, float]] = attrs.Factory(list)

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Returns the option at the next place, the last one for good."""
        last = len(self.picks) == 1
        place = self.picks[0] if last else self.picks.pop(0)
        return options[place]

    def gammavariate(self, alpha: float, beta: float) -> float:
        """Writes down what was asked and returns the next share."""
        self.asked.append((alpha, beta))
        return self.shares.pop(0)

    def uniform(self, low: float, high: float) -> float:
        """Takes the high end."""
        return high

    def dealt(self, players: int, depth: float) -> stacks.Table:
        """Deals stacks of the players with Hero in the first seat."""
        return stacks.RandomStacks(self, _LEVELS).deal(players, 0, (depth, depth))


def test_stacks_add_up_to_the_chips_of_the_table() -> None:
    chance = _Scripted([0], [1, 2, 4])
    dealing = stacks.RandomStacks(chance, _LEVELS)

    table = dealing.deal(4, 2, (2, 12))

    assert (table.level, table.small_blind, table.ante) == (9, 150, 60)
    assert table.big_blind == 300
    assert table.stacks == (2058, 4114, 3600, 8228)
    assert chance.asked == [(1.6, 1.0), (1.6, 1.0), (1.6, 1.0)]


def test_unrealistic_average_is_skipped() -> None:
    chance = _Scripted([1, 0], list(_EVEN))

    assert chance.dealt(6, 2).big_blind == 300


@pytest.mark.parametrize(('place', 'big_blind'), [(3, 750), (4, 100)])
def test_edges_of_the_average_are_dealt(place: int, big_blind: int) -> None:
    chance = _Scripted([place], list(_EVEN))

    assert chance.dealt(6, 12).big_blind == big_blind


@pytest.mark.parametrize('shares', [(1000, 1, 1), (5, 1, 1)])
def test_too_short_or_deep_others_are_redealt(shares: tuple[float, ...]) -> None:
    chance = _Scripted([2], [*shares, 1, 1, 1])

    assert chance.dealt(4, 2).stacks == (300, 5900, 5900, 5900)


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
    chance = _Scripted([place], list(shares))

    assert chance.dealt(len(dealt), depth).stacks == dealt


@pytest.mark.parametrize('depth', [1, 59])
def test_stacks_that_cannot_fit_are_refused(depth: float) -> None:
    chance = _Scripted([0], [1])

    with pytest.raises(stacks.UnfitStacksError):
        chance.dealt(2, depth)
