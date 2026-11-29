"""Facts that histories publish for other modules."""

from typing import Final, final
from uuid import UUID

import msgspec

from server.apps.histories.public.setups import Setup

HISTORIES_IMPORTED: Final = 'histories.v1.histories_imported'


@final
class HistoriesImported(msgspec.Struct, frozen=True):
    """Fact that an upload brought data for tournaments and new set-ups."""

    id: UUID
    tournaments: tuple[str, ...]
    setups: tuple[Setup, ...]
