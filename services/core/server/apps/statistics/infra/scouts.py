"""Tournaments summed up through the facades of histories and library."""

from typing import final

import attrs

from server.apps.histories.public.tournaments import Played, Tournaments
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.infra.tables import decisions, plan, seen
from server.apps.statistics.logic.decisions import Plan, Scored
from server.apps.statistics.logic.preflop import HERO
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.scouting import Digest, Scouted
from server.apps.statistics.logic.showing import Showing
from server.apps.statistics.logic.stages import Preflop

type Plans = dict[str, Plan]


@final
@attrs.define(slots=True, frozen=True)
class HistoryDigests:
    """Adapter: a tournament of histories summed up with the solutions of library."""

    _kept: Tournaments
    _solutions: Solutions

    def digest(self, tournament: str) -> Digest:
        """Returns the opponents and Hero's decisions of a tournament summed up."""
        played = [one for one in self._kept.tournament(tournament) if one.hands]
        plans = self._plans(played)
        return Digest(
            scouted=tuple(_scouted(one, plans) for one in played),
            decisions=tuple(one for each in played for one in _decided(each, plans)),
        )

    def _plans(self, played: list[Played]) -> Plans:
        """Returns the plans of the final-table hands of the tournaments solved."""
        hands = (hand for one in played for hand in one.hands)
        finals = [hand.number for hand in hands if hand.final_stage]
        return {one.hand: plan(one) for one in self._solutions.solved(finals)}


def _scouted(played: Played, plans: Plans) -> Scouted:
    """Returns the opponents of a tournament with hands, summed up next to Hero."""
    others = seen(played.hands, _rival)
    return Scouted(
        started=played.hands[0].played_at,
        buyin=tuple(summary.buyin for summary in played.summary),
        theirs=Preflop(others).pooled(),
        mine=Preflop(seen(played.hands, _hero)).pooled(),
        rivals=Rivals(_rivals(played, plans)).pooled(),
        shown=Showing(others).pooled(),
        number=played.tournament,
        finish=_finish(played),
    )


def _decided(played: Played, plans: Plans) -> tuple[Scored, ...]:
    """Returns Hero's decisions judged in the hands solved he sat in."""
    solved = [hand for hand in played.hands if hand.number in plans]
    seated = [hand for hand in solved if HERO in {seat.name for seat in hand.seats}]
    return tuple(
        scored
        for hand in seated
        for scored in decisions(hand, plans[hand.number], HERO)
        if scored.judged()
    )


def _rivals(played: Played, plans: Plans) -> tuple[Scored, ...]:
    """Returns the decisions of the opponents in the hands solved."""
    seated = [
        (hand, seat.name)
        for hand in played.hands
        if hand.number in plans
        for seat in hand.seats
        if _rival(seat.name)
    ]
    return tuple(
        scored
        for hand, name in seated
        for scored in decisions(hand, plans[hand.number], name)
    )


def _hero(name: str) -> bool:
    """Tells whether a player is Hero."""
    return name == HERO


def _rival(name: str) -> bool:
    """Tells whether a player is an opponent of Hero."""
    return name != HERO


def _finish(played: Played) -> tuple[Finish, ...]:
    """Returns the finishes of a tournament with hands, as its summary tells them."""
    started = played.hands[0].played_at
    final = any(hand.final_stage for hand in played.hands)
    return tuple(
        Finish(
            tournament=played.tournament,
            started=started,
            buyin=summary.buyin,
            place=summary.place,
            received=summary.received,
            final=final,
        )
        for summary in played.summary
    )
