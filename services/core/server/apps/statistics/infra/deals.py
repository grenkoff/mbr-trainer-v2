"""Hands of a tournament of histories as the results read them."""

from collections import Counter
from collections.abc import Sequence
from typing import Final, final

import attrs

from server.apps.histories.public.hands import Chips, Hand
from server.apps.histories.public.tournaments import Tournaments as Kept
from server.apps.statistics.infra.tables import cards
from server.apps.statistics.logic.allin import Deal
from server.apps.statistics.logic.pots import Bet, Pot
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.swings import Dealt

_FOLD: Final = 'fold'
_PREFLOP: Final = 'PRE'
_BETTING: Final = frozenset((_FOLD, 'check', 'call', 'bet', 'raise'))


@final
@attrs.define(slots=True, frozen=True)
class HistoryDeals:
    """Adapter: the hands of histories with the chips put in and the cards shown."""

    _kept: Kept

    def dealt(self, tournament: str) -> tuple[Dealt, ...]:
        """Returns the hands of a tournament in the order played."""
        return tuple(
            Dealt(_deal(hand), final=hand.final_stage)
            for played in self._kept.tournament(tournament)
            for hand in played.hands
        )

    def bounties(self, tournament: str) -> tuple[float, ...]:
        """Returns the bounties received in a tournament in buy-ins, if summed up."""
        return tuple(
            Finish(
                tournament=tournament,
                started=played.hands[0].played_at,
                buyin=summary.buyin,
                place=summary.place,
                received=summary.received,
                final=False,
            ).bounties()
            for played in self._kept.tournament(tournament)
            if played.hands
            for summary in played.summary
        )


def _deal(hand: Hand) -> Deal:
    """Returns a hand of histories as the results read it."""
    folded = {action.name for action in hand.actions if action.verb == _FOLD}
    names = [seat.name for seat in hand.seats]
    return Deal(
        stacks={seat.name: seat.stack for seat in hand.seats},
        put=_pot(hand).put(),
        live=tuple(name for name in names if name not in folded),
        shown={name: cards(hand, name) for name in names if cards(hand, name)},
        board=hand.board,
        last=_last(hand),
        collected=_summed(hand.collected),
    )


def _pot(hand: Hand) -> Pot:
    """Returns the bets of a hand with the chips returned uncalled."""
    bets = [
        Bet(action.name, action.verb, action.amount, action.to, action.street)
        for action in hand.actions
    ]
    return Pot(bets, _summed(hand.returned))


def _last(hand: Hand) -> str:
    """Returns the street of the last bet, call, check or fold of a hand."""
    streets = [action.street for action in hand.actions if action.verb in _BETTING]
    return streets[-1] if streets else _PREFLOP


def _summed(chips: Sequence[Chips]) -> Counter[str]:
    """Returns the chips of every player added up."""
    summed: Counter[str] = Counter()
    for one in chips:
        summed[one.name] += one.amount
    return summed
