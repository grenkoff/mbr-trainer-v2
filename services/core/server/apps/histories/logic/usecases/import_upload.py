"""Use case that imports an uploaded file of hand histories or summaries."""

from __future__ import annotations

from typing import TYPE_CHECKING, final

import attrs

from server.apps.histories.logic.batch import ImportReport
from server.apps.histories.logic.upload import Upload

if TYPE_CHECKING:
    from server.apps.histories.logic.histories import Histories


@final
@attrs.define(slots=True, frozen=True)
class ImportUpload:
    """Imports a hand history, a summary or a zip of them, once per file."""

    _histories: Histories

    def __call__(self, name: str, raw: bytes) -> ImportReport:
        """Keeps what is new in the file and reports it."""
        upload = Upload(name, raw)
        if self._histories.uploaded(upload.digest()):
            return ImportReport(name=name, duplicate=True)
        return self._histories.keep(upload.batch())
