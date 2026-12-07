"""Hands that arrive from histories: tournaments to chart and their deals."""

from typing import final

import attrs
import msgspec
from django.db import transaction

from server.apps.histories.public.events import HistoriesImported
from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Tournaments
from server.apps.statistics import models
from server.apps.statistics.infra.tables import cards, table
from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.stages import POSITIONS
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class StaleCharts:
    """Observer: the tournaments of every upload wait to be charted again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the tournaments of the fact as waiting."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        with transaction.atomic():
            for tournament in fact.tournaments:
                models.Chart.objects.update_or_create(
                    tournament=tournament,
                    defaults={'stale': True},
                )


@final
@attrs.define(slots=True, frozen=True)
class HistoryCharts:
    """Adapter: the hands of a tournament of histories as the leaks chart them."""

    _kept: Tournaments

    def dealt(self, tournament: str) -> tuple[Deal, ...]:
        """Returns the hands of a tournament with every position known."""
        return tuple(
            _deal(hand)
            for played in self._kept.tournament(tournament)
            for hand in played.hands
            if _seated(hand)
        )


def _seated(hand: Hand) -> bool:
    """Tells whether the players of a hand sit in the positions of its size."""
    positions = {seat.position for seat in hand.seats}
    return positions == set(POSITIONS[-len(hand.seats) :])


def _deal(hand: Hand) -> Deal:
    """Returns a hand of histories as the leaks chart it."""
    names = [seat.name for seat in hand.seats]
    return Deal(
        tournament=hand.tournament,
        final=hand.final_stage,
        buyin=hand.buyin,
        small_blind=hand.small_blind,
        ante=hand.ante,
        table=table(hand, ''),
        cards=tuple((name, cards(hand, name)) for name in names),
    )
