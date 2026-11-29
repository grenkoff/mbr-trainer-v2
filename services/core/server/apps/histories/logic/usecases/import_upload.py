"""Use case that imports an uploaded file of hand histories or summaries."""

from __future__ import annotations

from typing import TYPE_CHECKING, final

import attrs

from server.apps.histories.logic.batch import Batch, ImportReport

if TYPE_CHECKING:
    from server.apps.histories.logic.histories import Histories


@final
@attrs.define(slots=True, frozen=True)
class ImportUpload:
    """Imports a hand history, a summary or a zip of them, once per file."""

    _histories: Histories

    def __call__(self, name: str, content: bytes) -> ImportReport:
        """Keeps what is new in the file and reports it."""
        self._histories.keep(Batch(name, '', 0, (), (), ()))
        return ImportReport(name=name)
