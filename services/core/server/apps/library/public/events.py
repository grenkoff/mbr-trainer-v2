"""Facts that library publishes for other modules."""

from typing import Final, final
from uuid import UUID

import msgspec

SETUP_SOLVED: Final = 'library.v1.setup_solved'


@final
class SetupSolved(msgspec.Struct, frozen=True):
    """Fact that the set-up of a final-table hand was solved in a variant of a model."""

    id: UUID
    hand: str
    tournament: str
    variant: str
