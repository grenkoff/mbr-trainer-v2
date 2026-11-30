"""Set-ups that library copies from the facts of histories."""

from typing import Final, final

import attrs
import msgspec
from django.db import transaction

from server.apps.histories.public.events import HistoriesImported
from server.apps.library import models
from server.common.outbox.relay import Envelope

WITHOUT_OVERCALLS: Final = 'hrc-nooc'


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
                models.SolveJob.objects.get_or_create(
                    setup=kept,
                    variant=WITHOUT_OVERCALLS,
                )
