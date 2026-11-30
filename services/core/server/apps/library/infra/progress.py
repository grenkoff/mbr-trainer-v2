"""Jobs of the queue counted in the database of library."""

from typing import Final, final

import attrs
from django.db import models as orm

from server.apps.library import models
from server.apps.library.logic.progress import TableJobs

_PLAYERS: Final = 'setup__players'
_DONE: Final = 'done'


@final
@attrs.define(slots=True, frozen=True)
class StoredJobs:
    """Jobs of the queue counted by table size in the tables of library."""

    def tables(self) -> tuple[TableJobs, ...]:
        """Returns the jobs of every table size, smallest first."""
        rows = (
            models.SolveJob.objects
            .values(_PLAYERS)
            .annotate(
                queued=_counted('queued'),
                running=_counted('running'),
                done=_counted(_DONE),
                failed=_counted('failed'),
                seconds=orm.Avg('seconds', filter=orm.Q(status=_DONE), default=0),
            )
            .order_by(_PLAYERS)
        )
        return tuple(
            TableJobs(
                players=row[_PLAYERS],
                queued=row['queued'],
                running=row['running'],
                done=row[_DONE],
                failed=row['failed'],
                seconds=row['seconds'],
            )
            for row in rows
        )


def _counted(status: str) -> orm.Count:
    """Returns the count of the jobs in a status."""
    return orm.Count('id', filter=orm.Q(status=status))
