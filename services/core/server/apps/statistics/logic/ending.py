"""Last hand of the Rush, whose knockouts pay when the final table is short."""

import functools
from collections.abc import Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.allin import Allin, Outcome, Runouts
from server.apps.statistics.logic.envelopes import Envelopes
from server.apps.statistics.logic.preflop import HERO
from server.apps.statistics.logic.swings import Dealt, Swings

_SEATS: Final = 9


@final
@attrs.define(slots=True, frozen=True)
class Ending:
    """Hands of a tournament with the bounties received, if summed up."""

    _hands: Sequence[Dealt]
    _bounties: tuple[float, ...]
    _runouts: Runouts

    def swings(self) -> Swings:
        """Returns the knockouts paid at the end of the Rush and their expectation."""
        finals = [place for place, one in enumerate(self._hands) if one.final]
        return sum(
            (
                self._paid(start, bounties)
                for start in finals[:1]
                if start
                for bounties in self._bounties[:1]
            ),
            Swings(),
        )

    def _paid(self, start: int, bounties: float) -> Swings:
        """Returns the knockouts of the last Rush hand paid, and their expectation."""
        allin = Allin(self._hands[start - 1].deal, self._runouts)
        mine = self._mine(allin.actual(), start)
        shares = list(mine.values())
        paid = Envelopes().paid(bounties, self._known(), shares)
        names = list(mine)[: len(paid)]
        return Swings(
            knockouts_rush=sum(paid),
            knockouts_rush_ev=allin.expected(functools.partial(_won, names)),
        )

    def _mine(self, outcome: Outcome, start: int) -> dict[str, float]:
        """Returns the knockouts of Hero that may pay, the deepest player first."""
        stacks = self._hands[start - 1].deal.stacks
        slots = _SEATS - len(self._hands[start].deal.stacks)
        mine = [busted for busted in outcome.knockouts if _won((busted,), outcome)]
        mine.sort(key=stacks.__getitem__, reverse=True)
        return {busted: _won((busted,), outcome) for busted in mine[:slots]}

    def _known(self) -> list[float]:
        """Returns Hero's shares of every bounty won at the final table."""
        outcomes = [
            Allin(one.deal, self._runouts).actual() for one in self._hands if one.final
        ]
        return [
            _won((busted,), outcome)
            for outcome in outcomes
            for busted in outcome.knockouts
            if _won((busted,), outcome)
        ]


def _won(names: Sequence[str], outcome: Outcome) -> float:
    """Returns Hero's shares of the bounties of some players in an outcome."""
    return sum(
        part
        for busted in names
        for winner, part in outcome.knockouts.get(busted, ())
        if winner == HERO
    )
