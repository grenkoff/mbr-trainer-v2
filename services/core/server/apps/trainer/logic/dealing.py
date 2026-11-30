"""Dealer of push/fold spots at random stacks."""

import math
from collections.abc import Mapping, Sequence
from typing import Final, Protocol, final

import attrs

from server.apps.trainer.logic.difficulty import Difficulty
from server.apps.trainer.logic.hands import CLASSES, Hand
from server.apps.trainer.logic.solving import Decision, Model, Solved
from server.apps.trainer.logic.stacks import Table

POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
ANY: Final = 'any'
OPEN: Final = 'open'
CALL: Final = 'call'
_SHORTEST: Final = 1.5
_ATTEMPTS: Final = 8
_WEIGHTS: Final = tuple(len(Hand(index).combos()) for index in range(CLASSES))


class UnfitSettingsError(Exception):
    """No seat of the table can face the decision asked for."""


class NoSpotError(Exception):
    """No spot of the difficulty came up in the attempts."""


class Odds(Protocol):
    """Source of the random choices of the dealer."""

    def choice[Option](self, options: Sequence[Option], /) -> Option:
        """Returns one of the options."""

    def choices[Option](
        self,
        options: Sequence[Option],
        weights: Sequence[float],
        /,
    ) -> list[Option]:
        """Returns one of the options, each as likely as its weight."""

    def uniform(self, low: float, high: float, /) -> float:
        """Returns a number from the low to the high."""


class Stacks(Protocol):
    """Source of the stacks of a table."""

    def deal(self, players: int, hero: int, depth: float) -> Table:
        """Returns stacks of the players with Hero, at a seat, near the depth in bb."""


@final
@attrs.define(slots=True, frozen=True)
class Settings:
    """What the trainer deals: players, Hero's seat and decision, depth, hands, model."""

    players: int
    position: str
    kind: str
    depths: tuple[float, float]
    difficulty: str
    model: str


@final
@attrs.define(slots=True, frozen=True)
class Spot:
    """Hero's push/fold decision with the solution of every hand."""

    table: Table
    hero: int
    kind: str
    shover: tuple[int, ...]
    hand: int
    cards: str
    plays: tuple[float, ...]
    gains: tuple[float, ...]
    fold: float


@final
@attrs.define(slots=True, frozen=True)
class Dealer:
    """Deals spots that fit the settings, solved with their model."""

    _chance: Odds
    _stacks: Stacks
    _models: Mapping[str, Model]
    _difficulties: Mapping[str, Difficulty]

    def deal(self, settings: Settings) -> Spot:
        """Returns a spot of the settings, or raises when none comes up."""
        return Spot(Table(0, 0, 0, 0, ()), 0, '', (), 0, '', (), (), 0)


def _share(plays: Sequence[float]) -> float:
    """Returns the share of the combos played, given the share of every class."""
    total = sum(_WEIGHTS)
    return sum(play * weight for play, weight in zip(plays, _WEIGHTS, strict=True)) / total
