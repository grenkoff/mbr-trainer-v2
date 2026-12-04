"""Doubles of the odds, the stacks and the model of the dealer."""

from collections.abc import Sequence
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.trainer.logic import dealing, spots
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.solving import Decision, Solved
from server.apps.trainer.logic.stacks import Bounds, Table

TABLE: Final = Table(9, 150, 300, 60, (4500, 6000, 7500))
MODEL: Final = 'hrc'
_HANDS: Final = range(169)
_LINES: Final = (
    (0,),
    (1,),
    (0, 1),
    (0, 2),
    (1, 2),
    (0, 1, 2),
)


@final
@attrs.define(slots=True)
class Odds:
    """Odds that write down each ask, take the first choice and the last weighed."""

    asked: list[object] = attrs.Factory(list)

    def choice[Option](self, options: Sequence[Option]) -> Option:
        """Takes the first option."""
        self.asked.append(tuple(options))
        return options[0]

    def choices[Option](
        self,
        options: Sequence[Option],
        weights: Sequence[float],
    ) -> list[Option]:
        """Takes the last option."""
        self.asked.append((tuple(options), tuple(weights)))
        return [options[-1]]

    def uniform(self, low: float, high: float) -> float:
        """Takes the high end."""
        self.asked.append((low, high))
        return high


@final
@attrs.define(slots=True)
class ThreeHanded:
    """Stacks and a model that deal and solve one table, and remember the deals."""

    pushes: tuple[float, float]
    deals: list[tuple[int, int, Bounds]] = attrs.Factory(list)

    def deal(self, players: int, hero: int, bounds: Bounds) -> Table:
        """Writes the request down and returns the table."""
        self.deals.append((players, hero, bounds))
        return TABLE

    def solve(self, table: Table) -> Solved:
        """Returns the decisions of three players, the first two shoving as given."""
        first, second = self.pushes
        plays = (first, second, 0.5, 0.5, 0.5, 0.5)
        lines = zip(_LINES, plays, strict=True)
        decisions = tuple(starmap(self._decision, lines))
        return Solved((0, 1, 2), decisions)

    def dealer(self, odds: Odds, *, overcalls: bool = False) -> dealing.Dealer:
        """Returns a dealer of this table, its model solving overcalls or not."""
        models = {overcalls: {MODEL: self}}
        return dealing.Dealer(odds, {spots.RANDOM: self}, models, DIFFICULTIES)

    def _decision(self, key: tuple[int, ...], play: float) -> Decision:
        """Returns a decision that plays every class alike and gains half a buy-in."""
        plays = tuple(play for _ in _HANDS)
        gains = tuple(1.0 for _ in _HANDS)
        return Decision(key, plays, gains, 0.5)


def settings(
    position: str,
    kind: str,
    difficulty: str = 'natural',
    stacks: str = spots.RANDOM,
    *,
    overcalls: bool = False,
) -> spots.Settings:
    """Returns settings of three players at depths from 1 to 20 bb."""
    depths = (1, 20)
    return spots.Settings(
        3,
        position,
        kind,
        depths,
        difficulty,
        MODEL,
        stacks,
        overcalls,
    )
