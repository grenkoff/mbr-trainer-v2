"""Swings of the tournaments kept in the tables of statistics."""

from typing import final

import attrs
import msgspec
from django.db import transaction

from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics import models
from server.apps.statistics.logic.adjusted import Swings
from server.apps.statistics.logic.swung import Swung
from server.apps.statistics.logic.tournaments import Tournament, Tournaments
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class StoredSwings:
    """Tournaments whose swings wait to be computed, and the swings kept."""

    def stale(self) -> tuple[str, ...]:
        """Returns the first tournament whose swings wait to be computed, if any."""
        waiting = models.Swing.objects.filter(stale=True).order_by('id')
        return tuple(waiting.values_list('tournament', flat=True)[:1])

    def kept(self) -> dict[str, Swings]:
        """Returns the swings kept of every tournament, by its number."""
        return {
            swing.tournament: Swings(
                rush=swing.rush,
                rush_ev=swing.rush_ev,
                final=swing.final,
                final_ev=swing.final_ev,
                final_mine=swing.final_mine,
                final_others=swing.final_others,
            )
            for swing in models.Swing.objects.all()
        }

    def keep(self, tournament: str, swings: Swings) -> None:
        """Keeps the swings of a tournament, no longer waiting."""
        models.Swing.objects.update_or_create(
            tournament=tournament,
            defaults={'stale': False, **attrs.asdict(swings)},
        )


@final
@attrs.define(slots=True, frozen=True)
class SwungTournaments:
    """Decorator: the tournaments with the swings kept of each."""

    _tournaments: Tournaments
    _swung: Swung

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament played with its swings, if kept."""
        kept = self._swung.kept()
        return tuple(
            attrs.evolve(one, swings=kept.get(one.number, one.swings))
            for one in self._tournaments.played()
        )


@final
@attrs.define(slots=True, frozen=True)
class StaleSwings:
    """Observer: the tournaments of every upload wait for their swings again."""

    def receive(self, envelope: Envelope) -> None:
        """Marks the swings of the tournaments of the fact as waiting."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        with transaction.atomic():
            for tournament in fact.tournaments:
                models.Swing.objects.update_or_create(
                    tournament=tournament,
                    defaults={'stale': True},
                )
