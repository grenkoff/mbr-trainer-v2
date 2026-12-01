"""Results of a tournament as its hands went and adjusted for the all-ins shown."""

import functools
import itertools
import operator
from collections.abc import Mapping, Sequence
from typing import Protocol, final

import attrs

from server.apps.statistics.logic.allin import Allin, Deal, Outcome, Runouts
from server.apps.statistics.logic.preflop import HERO


class Money(Protocol):
    """Money of a player at the final table."""

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the money of a player after an outcome, in buy-ins."""


@final
@attrs.define(slots=True, frozen=True)
class Dealt:
    """Hand of a tournament, of the Rush or of the final table."""

    deal: Deal
    final: bool


class Deals(Protocol):
    """Hands of the tournaments as the results read them."""

    def dealt(self, tournament: str) -> tuple[Dealt, ...]:
        """Returns the hands of a tournament in the order played."""


@final
@attrs.define(slots=True, frozen=True)
class Swings:
    """Swings of Rush chips and final-table money, as they went and adjusted."""

    rush: float = 0
    rush_ev: float = 0
    final: float = 0
    final_ev: float = 0
    final_mine: float = 0
    final_others: float = 0
    start: float = 0
    knockouts: float = 0
    luck_mine: float = 0
    luck_others: float = 0
    knockouts_rush: float = 0
    knockouts_rush_ev: float = 0

    def __add__(self, other: Swings) -> Swings:
        """Returns the swings of two tournaments added up."""
        pairs = zip(attrs.astuple(self), attrs.astuple(other), strict=True)
        return Swings(*itertools.starmap(operator.add, pairs))


@final
@attrs.define(slots=True, frozen=True)
class Adjusted:
    """Hands of a tournament in order, run out by the boards and valued in money."""

    _hands: Sequence[Dealt]
    _runouts: Runouts
    _money: Money
    _bounties: tuple[float, ...] = ()

    def swings(self) -> Swings:
        """Returns the swings of Hero in the tournament."""
        swings = sum(map(self._swing, self._hands), Swings())
        return attrs.evolve(swings, start=self._start())

    def _start(self) -> float:
        """Returns the money of Hero at the start of the final table, if reached."""
        finals = [one.deal for one in self._hands if one.final][:1]
        return sum(
            self._money.money(HERO, deal.stacks, Outcome(1, deal.stacks, {}))
            for deal in finals
        )

    def _swing(self, dealt: Dealt) -> Swings:
        """Returns the swing of Hero in one hand."""
        allin = Allin(dealt.deal, self._runouts)
        if dealt.final:
            return self._final(dealt.deal, allin)
        return self._rush(dealt.deal, allin)

    def _rush(self, deal: Deal, allin: Allin) -> Swings:
        """Returns how Hero's chips went in a hand of the Rush and how they would."""
        start = deal.stacks[HERO]
        return Swings(
            rush=_chips(allin.actual()) - start,
            rush_ev=allin.expected(_chips) - start,
        )

    def _final(self, deal: Deal, allin: Allin) -> Swings:
        """Returns how Hero's money went in a hand of the final table and would."""
        worth = functools.partial(self._money.money, HERO, deal.stacks)
        before = worth(Outcome(1, deal.stacks, {}))
        actual = allin.actual()
        change = worth(actual) - before
        expected = allin.expected(worth) - before
        return _owned(deal, expected, change) + Swings(
            final=change,
            final_ev=expected,
            knockouts=actual.won(HERO),
        )


def _owned(deal: Deal, expected: float, change: float) -> Swings:
    """Returns the expectation and the luck of a hand, as Hero's or the others'."""
    luck = change - expected
    if HERO in deal.live:
        return Swings(final_mine=expected, luck_mine=luck)
    return Swings(final_others=expected, luck_others=luck)


def _chips(outcome: Outcome) -> float:
    """Returns the chips of Hero after an outcome."""
    return outcome.stacks[HERO]
