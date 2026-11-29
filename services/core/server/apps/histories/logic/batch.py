"""What an upload brings and what keeping it changed."""

from typing import final, override

import attrs

from server.apps.histories.public.hands import Hand
from server.apps.histories.public.setups import Setup
from server.apps.histories.public.tournaments import Summary


@final
@attrs.define(slots=True, frozen=True)
class KeptHand:
    """Hand with the text it was read from."""

    hand: Hand
    raw: str


@final
@attrs.define(slots=True, frozen=True)
class Batch:
    """Everything one upload brings: its files, hands, summaries and set-ups."""

    name: str
    digest: str
    files: int
    hands: tuple[KeptHand, ...]
    summaries: tuple[Summary, ...]
    setups: tuple[Setup, ...]


@final
@attrs.define(slots=True, frozen=True)
class ImportReport:
    """What an upload added: nothing at all when it was uploaded before."""

    name: str
    duplicate: bool = False
    files: int = 0
    hands: int = 0
    summaries: int = 0
    setups: int = 0
    tournaments: int = 0

    @override
    def __str__(self) -> str:
        """Returns what the upload added, in the words of the site."""
        if self.duplicate:
            return f'{self.name}: уже загружен'
        return (
            f'{self.name}: раздач {self.hands}, сводок {self.summaries}, '
            f'сетапов {self.setups}'
        )
