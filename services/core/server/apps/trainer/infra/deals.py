"""Spots dealt to Hero, kept in the database of the trainer."""

from typing import Any, final

import attrs

from server.apps.trainer import models
from server.apps.trainer.logic.deals import Kept
from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.spots import Seat, Settings, Spot
from server.apps.trainer.logic.stacks import Table

type Payload = dict[str, Any]


@final
@attrs.define(slots=True, frozen=True)
class StoredDeals:
    """Spots dealt to Hero, kept as JSON in the table of deals."""

    def keep(self, kept: Kept) -> str:
        """Keeps the spot with its settings and returns its id."""
        settings = attrs.asdict(kept.settings)
        payload = {**_payload(kept.spot), 'settings': settings}
        return str(models.Deal.objects.create(spot=payload).id)

    def find(self, deal: str) -> tuple[Kept, ...]:
        """Returns the spot of the id with its settings, or nothing."""
        kept = models.Deal.objects.filter(pk=deal).values_list('spot', flat=True)
        return tuple(Kept(_spot(payload), _settings(payload)) for payload in kept)


def _payload(spot: Spot) -> Payload:
    """Returns the spot as JSON."""
    table = spot.table
    decision = spot.decision
    return {
        'table': [table.level, table.small_blind, table.big_blind, table.ante],
        'stacks': list(table.stacks),
        'seat': [spot.seat.index, spot.seat.kind],
        'shover': list(spot.shover),
        'hand': [spot.hand, spot.cards],
        'key': list(decision.key),
        'plays': list(decision.plays),
        'gains': list(decision.gains),
        'fold': decision.fold,
    }


def _spot(payload: Payload) -> Spot:
    """Returns the spot kept as JSON."""
    hand, cards = payload['hand']
    index, kind = payload['seat']
    return Spot(
        _table(payload),
        Seat(index, kind),
        tuple(payload['shover']),
        hand,
        cards,
        _decision(payload),
    )


def _settings(payload: Payload) -> Settings:
    """Returns the settings a spot kept as JSON was dealt by."""
    fields = payload['settings']
    return Settings(**{**fields, 'depths': tuple(fields['depths'])})


def _table(payload: Payload) -> Table:
    """Returns the table of a spot kept as JSON."""
    level, small, big, ante = payload['table']
    return Table(level, small, big, ante, tuple(payload['stacks']))


def _decision(payload: Payload) -> Decision:
    """Returns the decision of a spot kept as JSON."""
    return Decision(
        tuple(payload['key']),
        tuple(payload['plays']),
        tuple(payload['gains']),
        payload['fold'],
    )
