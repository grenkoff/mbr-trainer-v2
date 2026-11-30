"""Tournaments of GG hand histories as other modules see them."""

from decimal import Decimal
from typing import Protocol, final

import msgspec

from server.apps.histories.public.hands import Hand


@final
class Summary(msgspec.Struct, frozen=True):
    """Summary of a tournament: its buy-in in parts, Hero's place and prize."""

    tournament: str
    buyin: Decimal
    prize_part: Decimal
    rake: Decimal
    bounty_part: Decimal
    place: int
    received: Decimal


@final
class Played(msgspec.Struct, frozen=True):
    """Tournament Hero played: its summary, if uploaded, and its hands in order."""

    tournament: str
    summary: tuple[Summary, ...]
    hands: tuple[Hand, ...]


class Tournaments(Protocol):
    """Facade: the tournaments Hero played, as histories keep them."""

    def played(self) -> tuple[Played, ...]:
        """Returns every tournament with its summary and hands in the order played."""

    def tournament(self, number: str) -> tuple[Played, ...]:
        """Returns the tournament of a number with its summary and hands, if kept."""
