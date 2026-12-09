"""Tournaments summed up once for the pages of the statistics."""

import datetime as dt
from decimal import Decimal
from typing import Final, Protocol, final

import attrs

from server.apps.statistics.logic.decisions import Pile, Scored
from server.apps.statistics.logic.pools import Pool
from server.apps.statistics.logic.results import Finish
from server.apps.statistics.logic.showing import Shown

LAYOUT: Final = 2


@final
@attrs.define(slots=True, frozen=True)
class Scouted:
    """One tournament summed up: number, start, buy-in, finish and opponents."""

    started: dt.datetime
    buyin: tuple[Decimal, ...]
    theirs: tuple[Pool, ...] = ()
    mine: tuple[Pool, ...] = ()
    rivals: tuple[Pile, ...] = ()
    shown: tuple[Shown, ...] = ()
    number: str = ''
    finish: tuple[Finish, ...] = ()


@final
@attrs.define(slots=True, frozen=True)
class Digest:
    """Tournament summed up: opponents, Hero's decisions and the layout they are in."""

    scouted: tuple[Scouted, ...] = ()
    decisions: tuple[Scored, ...] = ()
    layout: int = LAYOUT


@final
@attrs.define(slots=True, frozen=True)
class Waiting:
    """Tournament waiting to be summed up, as it was when it was last marked."""

    tournament: str
    version: int


class Digests(Protocol):
    """Tournaments waiting to be summed up, and their sums kept."""

    def stale(self) -> tuple[Waiting, ...]:
        """Returns the first tournament waiting, if any."""

    def keep(self, waiting: Waiting, digest: Digest) -> None:
        """Keeps the sums of a tournament waiting."""


class Digested(Protocol):
    """Tournaments summed up from their hands and solutions."""

    def digest(self, tournament: str) -> Digest:
        """Returns the opponents and Hero's decisions of a tournament summed up."""


class Scouting(Protocol):
    """Opponents of every tournament summed up."""

    def scouted(self) -> tuple[Scouted, ...]:
        """Returns the opponents of every tournament summed up."""
