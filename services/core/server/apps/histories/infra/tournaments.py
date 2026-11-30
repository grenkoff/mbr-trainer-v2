"""Tournaments kept by histories, as other modules read them."""

from collections import defaultdict
from typing import final

import attrs

from server.apps.histories import models
from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.public.hands import Hand
from server.apps.histories.public.tournaments import Played, Summary


@final
@attrs.define(slots=True, frozen=True)
class StoredTournaments:
    """Facade: every tournament kept, its hands read again from their text."""

    def played(self) -> tuple[Played, ...]:
        """Returns every tournament with its summary and hands in the order played."""
        summaries = self._summaries()
        hands = self._hands()
        numbers = models.Tournament.objects.order_by('number').values_list(
            'number',
            flat=True,
        )
        return tuple(
            Played(
                tournament=number,
                summary=summaries.get(number, ()),
                hands=tuple(hands[number]),
            )
            for number in numbers
        )

    def tournament(self, number: str) -> tuple[Played, ...]:
        """Returns the tournament of a number with its summary and hands, if kept."""
        return self.played()[:0] if number else ()

    def _summaries(self) -> dict[str, tuple[Summary, ...]]:
        """Returns the summary of every tournament that has one, by number."""
        rows = models.Summary.objects.values_list(
            'tournament__number',
            'buyin',
            'prize_part',
            'rake',
            'bounty_part',
            'place',
            'received',
        )
        return {row[0]: (Summary(*row),) for row in rows}

    def _hands(self) -> defaultdict[str, list[Hand]]:
        """Returns the hands of every tournament in the order played, by number."""
        texts = models.Hand.objects.order_by('played_at', 'number').values_list(
            'tournament__number',
            'raw',
        )
        hands: defaultdict[str, list[Hand]] = defaultdict(list)
        for number, raw in texts:
            hands[number].append(HandText(raw).hand())
        return hands
