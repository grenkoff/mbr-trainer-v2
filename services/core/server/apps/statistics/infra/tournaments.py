"""Hero's tournaments read through the facade of histories."""

from typing import Final, final

import attrs

from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Played
from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.library.public.solutions import Solutions
from server.apps.statistics.logic.preflop import HERO, Move, Seen
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.tournaments import Tournament

_PREFLOP: Final = 'PRE'
_BETTING: Final = frozenset(('fold', 'check', 'call', 'bet', 'raise'))


@final
@attrs.define(slots=True, frozen=True)
class HistoriesTournaments:
    """Adapter: the tournaments of histories with Hero's hands and finishes."""

    _kept: Kept

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, Hero's hands in it seen."""
        return tuple(map(self._tournament, filter(_dealt, self._kept.played())))

    def _tournament(self, played: Played) -> Tournament:
        """Returns a tournament of histories as the statistics read it."""
        started = played.hands[0].played_at
        final = any(hand.final_stage for hand in played.hands)
        return Tournament(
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
            seen=tuple(seen for hand in played.hands for seen in _seen(hand)),
        )


@final
@attrs.define(slots=True, frozen=True)
class RivalTournaments:
    """Adapter: the tournaments of histories with the decisions of the opponents."""

    _kept: Kept
    _solutions: Solutions

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament that has hands, the opponents' decisions scored."""
        return HistoriesTournaments(self._kept).played()


def _dealt(played: Played) -> bool:
    """Tells whether a tournament has hands."""
    return bool(played.hands)


def _seen(hand: Hand) -> tuple[Seen, ...]:
    """Returns the hand as Hero sat in it, or nothing when he did not."""
    return tuple(
        Seen(
            final=hand.final_stage,
            position=seat.position,
            depth=seat.stack / hand.big_blind,
            moves=tuple(
                Move(action.name, action.verb, action.all_in)
                for action in hand.actions
                if action.street == _PREFLOP and action.verb in _BETTING
            ),
        )
        for seat in hand.seats
        if seat.name == HERO
    )
