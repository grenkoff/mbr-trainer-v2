"""Set-ups that library copies from the facts of histories."""

from typing import Final, final

import attrs
import msgspec
from django.db import transaction

from server.apps.histories.public.events import HistoriesImported
from server.apps.library import models
from server.common.outbox.relay import Envelope

WITHOUT_OVERCALLS: Final = 'hrc-nooc'
WITH_OVERCALLS: Final = 'hrc'
OVERCALLED_MOST: Final = 5


@final
@attrs.define(slots=True, frozen=True)
class QueuedSetups:
    """Observer: keeps the set-ups of every upload and queues them for solving."""

    def receive(self, envelope: Envelope) -> None:
        """Keeps the new set-ups of the fact once, however often it comes."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        with transaction.atomic():
            for setup in fact.setups:
                kept, _ = models.Setup.objects.get_or_create(
                    hand=setup.hand,
                    defaults={
                        'tournament': setup.tournament,
                        'players': len(setup.stacks),
                        'level': setup.level,
                        'small_blind': setup.small_blind,
                        'big_blind': setup.big_blind,
                        'ante': setup.ante,
                        'stacks': list(setup.stacks),
                        'forced': setup.forced,
                    },
                )
                for variant in self._variants(kept.players):
                    models.SolveJob.objects.get_or_create(setup=kept, variant=variant)

    def _variants(self, players: int) -> tuple[str, ...]:
        """Returns the variants a set-up of the players is solved in."""
        if players > OVERCALLED_MOST:
            return (WITHOUT_OVERCALLS,)
        return (WITHOUT_OVERCALLS, WITH_OVERCALLS)
