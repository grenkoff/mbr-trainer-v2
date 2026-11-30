"""Jobs of the queue counted in the database of library."""

from typing import final

import attrs

from server.apps.library.logic.progress import TableJobs


@final
@attrs.define(slots=True, frozen=True)
class StoredJobs:
    """Jobs of the queue counted by table size in the tables of library."""

    def tables(self) -> tuple[TableJobs, ...]:
        """Returns the jobs of every table size, smallest first."""
        return ()
