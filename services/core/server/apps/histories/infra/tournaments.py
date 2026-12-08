"""Tournaments kept by histories, as other modules read them."""

from collections import defaultdict
from typing import Final, final

import attrs
import msgspec
from django.db.models import Case, QuerySet, TextField, Value, When

from server.apps.histories import models
from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Played, Summary

_READING: Final = msgspec.msgpack.Decoder(Hand)
_UNREAD: Final = Case(
    When(parsed__isnull=True, then='raw'),
    default=Value(''),
    output_field=TextField(),
)


@final
@attrs.define(slots=True, frozen=True)
class StoredTournaments:
    """Facade: every tournament kept with its hands as read when uploaded."""

    def played(self) -> tuple[Played, ...]:
        """Returns every tournament with its summary and hands in the order played."""
        return self._kept(models.Tournament.objects.all())

    def tournament(self, number: str) -> tuple[Played, ...]:
        """Returns the tournament of a number with its summary and hands, if kept."""
        return self._kept(models.Tournament.objects.filter(number=number))

    def _kept(self, chosen: QuerySet[models.Tournament]) -> tuple[Played, ...]:
        """Returns the tournaments chosen with their summaries and hands."""
        numbers = chosen.order_by('number')
        summaries = self._summaries(chosen)
        hands = self._hands(chosen)
        return tuple(
            Played(
                tournament=number,
                summary=summaries.get(number, ()),
                hands=tuple(hands[number]),
            )
            for number in numbers.values_list('number', flat=True)
        )

    def _summaries(
        self,
        chosen: QuerySet[models.Tournament],
    ) -> dict[str, tuple[Summary, ...]]:
        """Returns the summary of every tournament chosen that has one, by number."""
        rows = models.Summary.objects.filter(tournament__in=chosen).values_list(
            'tournament__number',
            'buyin',
            'prize_part',
            'rake',
            'bounty_part',
            'place',
            'received',
        )
        return {row[0]: (Summary(*row),) for row in rows}

    def _hands(
        self,
        chosen: QuerySet[models.Tournament],
    ) -> defaultdict[str, list[Hand]]:
        """Returns the hands of every tournament chosen in the order played."""
        rows = (
            models.Hand.objects
            .filter(tournament__in=chosen)
            .order_by('played_at', 'number')
            .annotate(text=_UNREAD)
            .values_list('tournament__number', 'parsed', 'text')
        )
        hands: defaultdict[str, list[Hand]] = defaultdict(list)
        for number, parsed, text in rows:
            hands[number].append(_hand(parsed, text))
        return hands


def _hand(parsed: bytes | memoryview | None, text: str) -> Hand:
    """Returns a hand as kept, or read from its text when kept before its reading."""
    if parsed is None:
        return HandText(text).hand()
    return _READING.decode(parsed)
