"""Tournaments read through the facades of histories and library."""

from collections.abc import Callable, Mapping, Sequence
from typing import final

import attrs

from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Played
from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.infra.tables import cards, decisions, plan, preflop
from server.apps.statistics.logic.decisions import Plan, Scored
from server.apps.statistics.logic.preflop import HERO, Seen
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.tournaments import Tournament

type Plans = Mapping[str, Plan]
type Chosen = Callable[[str], bool]


@final
@attrs.define(slots=True, frozen=True)
class HistoriesTournaments:
    """Adapter: the tournaments of histories with the hands seen and the finishes."""

    _kept: Kept

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, with the hands Hero was seen in."""
        return tuple(map(_tournament, filter(_dealt, self._kept.played())))


@final
@attrs.define(slots=True, frozen=True)
class RivalTournaments:
    """Adapter: the tournaments of histories with the decisions of the opponents."""

    _kept: Kept
    _solutions: Solutions

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, the opponents' decisions scored."""
        played = [one for one in self._kept.played() if one.hands]
        numbers = [
            hand.number for one in played for hand in one.hands if hand.final_stage
        ]
        plans = {
            solution.hand: plan(solution)
            for solution in self._solutions.solved(numbers)
        }
        return tuple(
            attrs.evolve(
                _tournament(one),
                others=_seen(one.hands, _rival),
                rivals=_rivals(one.hands, plans),
            )
            for one in played
        )


def _dealt(played: Played) -> bool:
    """Tells whether a tournament has hands."""
    return bool(played.hands)


def _tournament(played: Played) -> Tournament:
    """Returns a tournament of histories as the statistics read it, Hero's hands."""
    started = played.hands[0].played_at
    final = any(hand.final_stage for hand in played.hands)
    return Tournament(
        number=played.tournament,
        started=started,
        buyin=tuple(summary.buyin for summary in played.summary),
        finish=tuple(
            Finish(
                tournament=played.tournament,
                started=started,
                buyin=summary.buyin,
                place=summary.place,
                received=summary.received,
                final=final,
            )
            for summary in played.summary
        ),
        seen=_seen(played.hands, lambda name: name == HERO),
    )


def _seen(hands: Sequence[Hand], chosen: Chosen) -> tuple[Seen, ...]:
    """Returns the hands as the players chosen sat in them."""
    played = ((hand, preflop(hand)) for hand in hands)
    return tuple(
        Seen(
            final=hand.final_stage,
            position=seat.position,
            depth=seat.stack / hand.big_blind,
            moves=moves,
            player=seat.name,
            cards=cards(hand, seat.name),
        )
        for hand, moves in played
        for seat in hand.seats
        if chosen(seat.name)
    )


def _rival(name: str) -> bool:
    """Tells whether a player is an opponent of Hero."""
    return name != HERO


def _rivals(hands: Sequence[Hand], plans: Plans) -> tuple[Scored, ...]:
    """Returns the decisions of the opponents in the hands solved."""
    seated = [
        (hand, seat.name)
        for hand in hands
        if hand.number in plans
        for seat in hand.seats
        if seat.name != HERO
    ]
    return tuple(
        scored
        for hand, name in seated
        for scored in decisions(hand, plans[hand.number], name)
    )
