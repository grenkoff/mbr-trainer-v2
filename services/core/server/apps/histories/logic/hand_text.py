"""Text of one hand of a GG hand history."""

import datetime as dt
import itertools
import re
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.histories.logic.positions import Positions
from server.apps.histories.public.hands import Action, Hand, Seat

_HEADER: Final = re.compile(
    r'^Poker Hand #(?P<number>\S+): Tournament #(?P<tournament>\d+), .*? - '
    r'Level(?P<level>\d+)\((?P<sb>[\d,]+)/(?P<bb>[\d,]+)\((?P<ante>[\d,]+)\)\) - '
    r'(?P<time>\d{4}/\d\d/\d\d \d\d:\d\d:\d\d)',
)
_TABLE: Final = re.compile(
    r"^Table '[^']*' (?P<seats>\d+)-max Seat #(?P<button>\d+) is the button",
)
_SEAT: Final = re.compile(
    r'^Seat (?P<seat>\d+): (?P<name>\S+) \((?P<stack>[\d,]+) in chips\)',
)
_DEALT: Final = re.compile(r'^Dealt to Hero \[(?P<cards>[^\]]+)\]')
_ACTION: Final = re.compile(
    r'^(?P<name>[^:\s]+): (?P<verb>posts the ante|posts small blind|'
    r'posts big blind|folds|checks|calls|bets|raises|shows)'
    r'(?: (?P<amount>[\d,]+))?',
)
_NAME: Final = 'name'
_TIME: Final = '%Y/%m/%d %H:%M:%S'
_FINAL_TABLE_SEATS: Final = 9
_VERBS: Final = MappingProxyType({
    'posts the ante': 'ante',
    'posts small blind': 'sb',
    'posts big blind': 'bb',
    'folds': 'fold',
    'checks': 'check',
    'calls': 'call',
    'bets': 'bet',
    'raises': 'raise',
    'shows': 'show',
})


@final
class UnreadableHandError(ValueError):
    """Raised when a text is not a hand of a GG hand history."""

    __slots__ = ()


@final
@attrs.define(slots=True, frozen=True)
class HandText:
    """Text of one hand as GG writes it in a hand history."""

    _text: str

    def hand(self) -> Hand:
        """Reads the hand, or raises UnreadableHandError."""
        lines = (
            *(line.rstrip() for line in self._text.strip().splitlines()),
            '',
            '',
        )
        header = _HEADER.match(lines[0])
        table = _TABLE.match(lines[1])
        if header is None or table is None:
            raise UnreadableHandError(lines[0])
        body = itertools.takewhile(
            lambda line: not line.startswith('*** SUMMARY'),
            lines[2:],
        )
        return HandLines(tuple(body)).hand(header, table)


@final
@attrs.define(slots=True, frozen=True)
class HandLines:
    """Lines of a hand between its table line and its summary."""

    _lines: tuple[str, ...]

    def hand(self, header: re.Match[str], table: re.Match[str]) -> Hand:
        """Returns the hand of these lines under its header and table lines."""
        actions = tuple(
            Action(
                name=match[_NAME],
                verb=_VERBS[match['verb']],
                amount=_chips(match['amount']),
            )
            for match in self._matches(_ACTION)
        )
        return Hand(
            number=header['number'],
            tournament=header['tournament'],
            level=int(header['level']),
            small_blind=_chips(header['sb']),
            big_blind=_chips(header['bb']),
            ante=_chips(header['ante']),
            played_at=_moment(header['time']),
            final_stage=int(table['seats']) == _FINAL_TABLE_SEATS,
            seats=self._seats(int(table['button']), actions),
            hero_cards=self._hero_cards(),
            actions=actions,
        )

    def _seats(self, button: int, actions: tuple[Action, ...]) -> tuple[Seat, ...]:
        """Returns the seats with the positions of their players."""
        seats = self._matches(_SEAT)
        posters = {action.verb: action.name for action in reversed(actions)}
        positions = Positions(
            tuple((int(seat['seat']), seat[_NAME]) for seat in seats),
            button,
            posters.get('sb', ''),
            posters.get('bb', ''),
        ).named()
        return tuple(
            Seat(
                name=seat[_NAME],
                stack=_chips(seat['stack']),
                position=positions.get(seat[_NAME], ''),
            )
            for seat in seats
        )

    def _hero_cards(self) -> tuple[str, ...]:
        """Returns the cards dealt to Hero, or none."""
        dealt = self._matches(_DEALT)
        return tuple(dealt[0]['cards'].split()) if dealt else ()

    def _matches(self, pattern: re.Pattern[str]) -> list[re.Match[str]]:
        """Returns the matches of the pattern in the lines, in their order."""
        found = map(pattern.match, self._lines)
        return [match for match in found if match is not None]


def _chips(text: str | None) -> int:
    """Returns the number of chips written with thousands separators."""
    return int(text.replace(',', '')) if text else 0


def _moment(text: str) -> dt.datetime:
    """Returns the time of a hand as GG writes it."""
    return dt.datetime.strptime(text, _TIME).replace(tzinfo=dt.UTC)
