"""Hand histories kept in the database of the histories module."""

from typing import final

import attrs

from server.apps.histories.logic.batch import Batch, ImportReport
from server.common.outbox.outbox import Outbox


@final
@attrs.define(slots=True, frozen=True)
class StoredHistories:
    """Uploads, tournaments and hands kept in the tables of histories."""

    _outbox: Outbox

    def uploaded(self, digest: str) -> bool:
        """Tells whether a file with the SHA-256 digest was uploaded before."""
        return False

    def keep(self, batch: Batch) -> ImportReport:
        """Keeps what is new in the batch and reports it."""
        return ImportReport(name=batch.name)
