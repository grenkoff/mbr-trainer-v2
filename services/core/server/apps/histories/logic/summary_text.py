"""Text of a GG tournament summary."""

import re
from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.histories.public.tournaments import Summary

BOM: Final = '\N{ZERO WIDTH NO-BREAK SPACE}'
_TOURNAMENT: Final = re.compile(
    r'^Tournament #(?P<tournament>\d+), .*? \$(?P<buyin>[\d.]+),',
    re.MULTILINE,
)
_BUYIN: Final = re.compile(
    r'^Buy-in: \$(?P<prize>[\d.]+)\+\$(?P<rake>[\d.]+)\+\$(?P<bounty>[\d.]+)',
    re.MULTILINE,
)
_PLACE: Final = re.compile(
    r'^(?P<place>\d+)(?:st|nd|rd|th) : Hero, \$(?P<received>[\d.]+)',
    re.MULTILINE,
)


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
        text = self._text.lstrip(BOM)
        tournament = _TOURNAMENT.search(text)
        buyin = _BUYIN.search(text)
        place = _PLACE.search(text)
        if tournament is None or buyin is None or place is None:
            raise UnreadableSummaryError(text.partition('\n')[0])
        return Summary(
            tournament=tournament['tournament'],
            buyin=Decimal(tournament['buyin']),
            prize_part=Decimal(buyin['prize']),
            rake=Decimal(buyin['rake']),
            bounty_part=Decimal(buyin['bounty']),
            place=int(place['place']),
            received=Decimal(place['received']),
        )
