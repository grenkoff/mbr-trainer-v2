"""Pot of a showdown cut into layers, each going to the best hands that reach it."""

import itertools
from collections.abc import Mapping, Sequence
from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class Layer:
    """Part of a pot up to a level of chips, with the players who win it."""

    level: int
    chips: int
    winners: tuple[str, ...]

    def share(self, name: str) -> float:
        """Returns the chips of the layer a player wins."""
        return self.chips / len(self.winners) if name in self.winners else 0


@final
@attrs.define(slots=True, frozen=True)
class Split:
    """Chips the players put in, the players left and how many beat each one."""

    _put: Mapping[str, int]
    _live: Sequence[str]
    _beaten: Mapping[str, int]

    def layers(self) -> tuple[Layer, ...]:
        """Returns the main pot and every side pot, the lowest first."""
        levels = sorted({self._put[name] for name in self._live})
        edges = itertools.pairwise((0, *levels))
        return tuple(itertools.starmap(self._layer, edges))

    def _layer(self, low: int, high: int) -> Layer:
        """Returns the layer between two levels with its winners."""
        chips = self._below(high) - self._below(low)
        eligible = [name for name in self._live if self._put[name] >= high]
        best = min(self._beaten[name] for name in eligible)
        winners = tuple(name for name in eligible if self._beaten[name] == best)
        return Layer(high, chips, winners)

    def _below(self, level: int) -> int:
        """Returns the chips the players put in up to a level."""
        return sum(min(put, level) for put in self._put.values())
