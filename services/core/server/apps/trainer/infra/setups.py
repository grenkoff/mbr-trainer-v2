"""Set-ups of final tables that the trainer copies from the facts of histories."""

from typing import final

import attrs
import msgspec

from server.apps.histories.public.events import HistoriesImported
from server.apps.histories.public.setups import Setup
from server.apps.trainer import models
from server.apps.trainer.logic.stacks import Table
from server.common.outbox.relay import Envelope


@final
@attrs.define(slots=True, frozen=True)
class KeptSetups:
    """Observer: keeps the set-ups of every upload."""

    def receive(self, envelope: Envelope) -> None:
        """Keeps the new set-ups of the fact once, however often it comes."""
        fact = msgspec.convert(envelope.payload, HistoriesImported)
        models.Setup.objects.bulk_create(
            [self._row(setup) for setup in fact.setups],
            ignore_conflicts=True,
        )

    def _row(self, setup: Setup) -> models.Setup:
        """Returns the row of a set-up."""
        return models.Setup(
            hand=setup.hand,
            players=len(setup.stacks),
            stacks=list(setup.stacks),
            forced=setup.forced,
            level=setup.level,
            small_blind=setup.small_blind,
            big_blind=setup.big_blind,
            ante=setup.ante,
        )


@final
@attrs.define(slots=True, frozen=True)
class StoredSetups:
    """Set-ups of final tables the trainer keeps."""

    def tables(self, players: int) -> tuple[Table, ...]:
        """Returns the tables of the players kept, but those all-in from posting."""
        rows = (
            models.Setup.objects
            .filter(players=players, forced=False)
            .order_by('hand')
            .values_list('level', 'small_blind', 'big_blind', 'ante', 'stacks')
        )
        return tuple(map(self._table, rows))

    def _table(self, row: tuple[int, int, int, int, list[int]]) -> Table:
        """Returns the table of a row of a set-up."""
        level, small, big, ante = row[:-1]
        return Table(level, small, big, ante, tuple(row[-1]))
