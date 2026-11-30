"""Hero's decisions read through the facades of histories and library."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Tournaments
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.infra.tables import decisions, plan
from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.preflop import HERO


@final
@attrs.define(slots=True, frozen=True)
class ScoredDecisions:
    """Adapter: Hero's final-table hands scored against the solutions of library."""

    _tournaments: Tournaments
    _solutions: Solutions

    def scored(self) -> tuple[Scored, ...]:
        """Returns Hero's push/fold decisions of every hand solved."""
        hands = [
            hand
            for played in self._tournaments.played()
            for hand in played.hands
            if hand.final_stage and any(seat.name == HERO for seat in hand.seats)
        ]
        numbers = [hand.number for hand in hands]
        plans = {
            solution.hand: plan(solution)
            for solution in self._solutions.solved(numbers)
        }
        return tuple(
            scored
            for hand in hands
            if hand.number in plans
            for scored in decisions(hand, plans[hand.number], HERO)
            if scored.judged()
        )
