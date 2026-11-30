"""Cards and chips a hand ends with, read from its lines."""

import re
from typing import Final, final

import attrs

from server.apps.histories.public.hands import Chips, Shown

_CARD: Final = re.compile(r'[2-9TJQKA][cdhs]')
_DEALT: Final = re.compile(r'^Dealt to Hero \[(?P<cards>[^\]]+)\]')
_BOARD: Final = re.compile(r'^\*\*\* (?:FLOP|TURN|RIVER) \*\*\* (?P<cards>.+)$')
_SHOWS: Final = re.compile(r'^(?P<name>[^:\s]+): shows \[(?P<cards>[^\]]+)\]')
_COLLECTED: Final = re.compile(
    r'^(?P<name>\S+) collected (?P<amount>[\d,]+) from pot',
)
_RETURNED: Final = re.compile(
    r'^Uncalled bet \((?P<amount>[\d,]+)\) returned to (?P<name>\S+)',
)
_NAME: Final = 'name'


@final
@attrs.define(slots=True, frozen=True)
class Showdown:
    """Lines of a hand read for its cards and the chips it pays out."""

    _lines: tuple[str, ...]

    def cards(self) -> tuple[str, ...]:
        """Returns Hero's two cards, or nothing when he was not dealt in."""
        dealt = self._matches(_DEALT)
        if not dealt:
            return ()
        return _cards(dealt[0])

    def board(self) -> tuple[str, ...]:
        """Returns the community cards dealt, the latest street holding them all."""
        streets = self._matches(_BOARD)
        if not streets:
            return ()
        return _cards(streets[-1])

    def shown(self) -> tuple[Shown, ...]:
        """Returns the cards every player showed, in the order shown."""
        return tuple(
            Shown(name=match[_NAME], cards=_cards(match))
            for match in self._matches(_SHOWS)
        )

    def collected(self) -> tuple[Chips, ...]:
        """Returns the chips every winner collected from the pots."""
        return self._chips(_COLLECTED)

    def returned(self) -> tuple[Chips, ...]:
        """Returns the bets returned uncalled."""
        return self._chips(_RETURNED)

    def _chips(self, pattern: re.Pattern[str]) -> tuple[Chips, ...]:
        """Returns the chips of the lines matching a pattern."""
        return tuple(
            Chips(name=match[_NAME], amount=_amount(match))
            for match in self._matches(pattern)
        )

    def _matches(self, pattern: re.Pattern[str]) -> list[re.Match[str]]:
        """Returns the matches of a pattern in the lines, in their order."""
        found = map(pattern.match, self._lines)
        return [match for match in found if match is not None]


def _cards(match: re.Match[str]) -> tuple[str, ...]:
    """Returns the cards written in a matched line."""
    return tuple(_CARD.findall(match['cards']))


def _amount(match: re.Match[str]) -> int:
    """Returns the chips written in a matched line."""
    return int(match['amount'].replace(',', ''))
