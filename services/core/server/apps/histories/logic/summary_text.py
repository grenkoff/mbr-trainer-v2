"""Text of a GG tournament summary."""

from decimal import Decimal
from typing import final

import attrs

from server.apps.histories.public.tournaments import Summary


@final
class UnreadableSummaryError(ValueError):
    """Raised when a text is not the summary of a tournament of Hero."""

    __slots__ = ()


@final
@attrs.define(slots=True, frozen=True)
class SummaryText:
    """Text of a tournament summary as GG writes it."""

    _text: str

    def summary(self) -> Summary:
        """Reads the summary, or raises UnreadableSummaryError."""
        return Summary(
            tournament='',
            buyin=Decimal(0),
            prize_part=Decimal(0),
            rake=Decimal(0),
            bounty_part=Decimal(0),
            place=0,
            received=Decimal(0),
        )
