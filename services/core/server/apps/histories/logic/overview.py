"""What the module holds, as the upload page shows it."""

import datetime as dt
from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class UploadRow:
    """One of the latest uploads with what it added."""

    name: str
    uploaded_at: dt.datetime
    hands: int
    summaries: int


@final
@attrs.define(slots=True, frozen=True)
class Overview:
    """Totals of the module and its latest uploads, newest first."""

    tournaments: int
    summaries: int
    hands: int
    setups: int
    played: tuple[dt.datetime, ...]
    uploads: tuple[UploadRow, ...]
