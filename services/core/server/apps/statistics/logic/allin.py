"""Outcomes of a hand: run out over the boards to come when its all-in was shown."""

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from types import MappingProxyType
from typing import Final, Protocol, final

import attrs

from server.apps.statistics.logic.layers import Layer, Split

type Shares = tuple[tuple[str, float], ...]
type Ranked = Sequence[tuple[Sequence[int], float]]

_DEALT: Final = MappingProxyType({'PRE': 0, 'FLOP': 3, 'TURN': 4, 'RIVER': 5})
_FULL: Final = 5


class Runouts(Protocol):
    """Shown hands run out over the boards still to come."""

    def outcomes(
        self,
        holes: Sequence[tuple[str, ...]],
        board: Sequence[str],
    ) -> Ranked:
        """Returns how many players beat each one, with its probability, per outcome."""


@final
@attrs.define(slots=True, frozen=True)
class Deal:
    """Hand as the results read it: chips, players left, cards shown, the board."""

    stacks: Mapping[str, int]
    put: Mapping[str, int]
    live: tuple[str, ...]
    shown: Mapping[str, tuple[str, ...]]
    board: tuple[str, ...]
    last: str
    collected: Mapping[str, int]

    def after(self, won: Mapping[str, float]) -> dict[str, float]:
        """Returns the stacks after the hand, with the chips every player won."""
        spent = Counter(self.put)
        gained = Counter(won)
        return {
            name: chips - spent[name] + gained[name]
            for name, chips in self.stacks.items()
        }

    def dealt(self) -> int:
        """Returns how many cards of the board were dealt when the betting ended."""
        return _DEALT[self.last]

    def busted(self, stacks: Mapping[str, float]) -> list[str]:
        """Returns the players with chips before the hand and none after it."""
        return [
            name for name, chips in stacks.items() if chips <= 0 < self.stacks[name]
        ]


@final
@attrs.define(slots=True, frozen=True)
class Outcome:
    """Way a hand may end: its chance, the stacks after it and who won whose bounty."""

    chance: float
    stacks: Mapping[str, float]
    knockouts: Mapping[str, Shares]

    def alive(self) -> dict[str, float]:
        """Returns the players with chips after the hand."""
        return {name: chips for name, chips in self.stacks.items() if chips > 0}

    def won(self, name: str) -> float:
        """Returns the shares of the bounties a player won in the hand."""
        return sum(
            part
            for shares in self.knockouts.values()
            for winner, part in shares
            if winner == name
        )


@final
@attrs.define(slots=True, frozen=True)
class Allin:
    """Hand whose all-in counts at its expectation when every hand left was shown."""

    _deal: Deal
    _runouts: Runouts

    def outcomes(self) -> tuple[Outcome, ...]:
        """Returns the outcomes over the boards to come, or the one it had."""
        if not self.adjusted():
            return (self._history(),)
        return self._run(self._deal.board[: self._deal.dealt()])

    def actual(self) -> Outcome:
        """Returns the outcome the hand had."""
        if self.adjusted() and len(self._deal.board) == _FULL:
            return self._run(self._deal.board)[0]
        return self._history()

    def expected(self, measure: Callable[[Outcome], float]) -> float:
        """Returns the expectation of a measure over the outcomes of the hand."""
        return sum(one.chance * measure(one) for one in self.outcomes())

    def adjusted(self) -> bool:
        """Tells whether the hand runs out over the boards to come."""
        deal = self._deal
        shown = all(name in deal.shown for name in deal.live)
        return len(deal.live) > 1 and shown and deal.dealt() < _FULL

    def _run(self, board: Sequence[str]) -> tuple[Outcome, ...]:
        """Returns the outcomes of the shown hands over the boards that complete one."""
        live = self._deal.live
        holes = [self._deal.shown[name] for name in live]
        return tuple(
            self._outcome(chance, dict(zip(live, beaten, strict=True)))
            for beaten, chance in self._runouts.outcomes(holes, board)
        )

    def _outcome(self, chance: float, beaten: Mapping[str, int]) -> Outcome:
        """Returns an outcome where so many players beat each one."""
        deal = self._deal
        layers = Split(deal.put, deal.live, beaten).layers()
        won = {name: _won(layers, name) for name in deal.live}
        stacks = deal.after(won)
        knockouts = {
            name: _shared(_reached(layers, deal.put[name]).winners)
            for name in deal.busted(stacks)
        }
        return Outcome(chance, stacks, knockouts)

    def _history(self) -> Outcome:
        """Returns the outcome of the hand history, a bounty shared by who collected."""
        deal = self._deal
        stacks = deal.after(deal.collected)
        winners = tuple(name for name in deal.live if name in deal.collected)
        knockouts = {name: _shared(winners) for name in deal.busted(stacks)}
        return Outcome(1, stacks, knockouts)


def _won(layers: Sequence[Layer], name: str) -> float:
    """Returns the chips a player won from every layer."""
    return sum(layer.share(name) for layer in layers)


def _reached(layers: Sequence[Layer], chips: int) -> Layer:
    """Returns the layer that took the last chips of a player."""
    return next(layer for layer in layers if layer.level >= chips)


def _shared(winners: Sequence[str]) -> Shares:
    """Returns a bounty shared evenly by its winners."""
    return tuple((name, 1 / len(winners)) for name in winners)
