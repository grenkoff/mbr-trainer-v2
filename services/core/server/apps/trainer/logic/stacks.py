"""Random stacks of a final table at a blind level of the final stage."""

import math
from collections.abc import Sequence
from typing import Final, Protocol, final

import attrs

type Level = tuple[int, int, int, int]
type Bounds = tuple[float, float]

FINAL_STAGE: Final[tuple[Level, ...]] = (
    (4, 40, 80, 16),
    (5, 50, 100, 20),
    (6, 60, 120, 24),
    (7, 75, 150, 30),
    (8, 100, 200, 40),
    (9, 150, 300, 60),
    (10, 200, 400, 80),
    (11, 300, 600, 120),
    (12, 400, 800, 160),
    (13, 500, 1000, 200),
)
_CHIPS: Final = 18000
_SHORTEST: Final = 1.5
_DEEPEST: Final = 70
_AVERAGE: Final = (4, 30)
_SPREAD: Final = (1.6, 1.0)
_ATTEMPTS: Final = 200


class Chance(Protocol):
    """Source of random choices."""

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Returns one of the options."""

    def gammavariate(self, shape: float, scale: float, /) -> float:
        """Returns a number of the gamma distribution of the shape and the scale."""

    def uniform(self, low: float, high: float, /) -> float:
        """Returns a number from the low to the high."""


class UnfitStacksError(Exception):
    """No blind level gives stacks that fit the request."""


@final
@attrs.define(slots=True, frozen=True)
class Table:
    """Blind level and the stacks before posting, in preflop order."""

    level: int
    small_blind: int
    big_blind: int
    ante: int
    stacks: tuple[int, ...]


@final
@attrs.define(slots=True, frozen=True)
class RandomStacks:
    """Deals stacks at a random level, Hero near the depth asked for."""

    _chance: Chance
    _levels: tuple[Level, ...]

    def deal(self, players: int, hero: int, bounds: Bounds) -> Table:
        """Returns stacks of the players with Hero, at a seat, at a depth in bounds."""
        return self._dealt(players, hero, self._chance.uniform(*bounds))

    def _dealt(self, players: int, hero: int, depth: float) -> Table:
        """Returns stacks of the players with Hero, at a seat, near the depth in bb."""
        for _ in range(_ATTEMPTS):
            level, small, big, ante = self._chance.choice(self._levels)
            stacks = self._stacks(players, hero, round(depth * big), big)
            if stacks:
                return Table(level, small, big, ante, stacks)
        raise UnfitStacksError(players, hero, depth)

    def _stacks(
        self,
        players: int,
        hero: int,
        chips: int,
        big: int,
    ) -> tuple[int, ...]:
        """Returns the stacks with Hero's chips at his seat, or nothing if none fit."""
        rest = _CHIPS - chips
        shortest = _SHORTEST * big
        low, high = _AVERAGE
        if chips < shortest or rest < (players - 1) * shortest:
            return ()
        if not low * big * players <= _CHIPS <= high * big * players:
            return ()
        others = self._others(players - 1, rest)
        if min(others) < shortest or max(others) > _DEEPEST * big:
            return ()
        return (*others[:hero], chips, *others[hero:])

    def _others(self, count: int, rest: int) -> list[int]:
        """Returns the stacks of the other players, which add up to the rest."""
        shape, scale = _SPREAD
        shares = [self._chance.gammavariate(shape, scale) for _ in range(count)]
        total = sum(shares)
        others = [math.floor(share / total * rest) for share in shares]
        others[0] += rest - sum(others)
        return others
