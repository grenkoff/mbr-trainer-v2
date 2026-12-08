"""Tournaments as the statistics read them, and the filter of a page."""

import datetime as dt
from decimal import Decimal
from typing import Protocol, final

import attrs

from server.apps.statistics.logic.decisions import Scored
from server.apps.statistics.logic.preflop import Seen
from server.apps.statistics.logic.results import Finish, Totals
from server.apps.statistics.logic.rivals import Rivals
from server.apps.statistics.logic.scouting import Scouted
from server.apps.statistics.logic.showing import Showing
from server.apps.statistics.logic.stages import Stage
from server.apps.statistics.logic.swings import Swings
from server.apps.statistics.logic.yields import Curves, Finals, Returns


@final
@attrs.define(slots=True, frozen=True)
class Tournament:
    """Tournament with its start, buy-in, finish if any, Hero's hands and the rest."""

    started: dt.datetime
    buyin: tuple[Decimal, ...]
    finish: tuple[Finish, ...]
    seen: tuple[Seen, ...]
    others: tuple[Seen, ...] = ()
    rivals: tuple[Scored, ...] = ()
    number: str = ''
    swings: Swings = attrs.field(factory=Swings)


class Tournaments(Protocol):
    """Hero's tournaments."""

    def played(self) -> tuple[Tournament, ...]:
        """Returns every tournament Hero played."""


@final
@attrs.define(slots=True, frozen=True)
class Filter:
    """Tournaments started between two days, of one buy-in or of any."""

    first: dt.date = dt.date.min
    last: dt.date = dt.date.max
    buyin: tuple[Decimal, ...] = ()

    def keeps(self, tournament: Tournament | Scouted) -> bool:
        """Tells whether a tournament passes the filter."""
        within = self.first <= tournament.started.date() <= self.last
        return within and (not self.buyin or tournament.buyin == self.buyin)


@final
@attrs.define(slots=True, frozen=True)
class Stats:
    """Results and preflop counts of the tournaments filtered, and every buy-in."""

    totals: Totals
    stages: tuple[Stage, ...]
    buyins: tuple[Decimal, ...]
    swings: Swings = attrs.field(factory=Swings)
    returns: Returns = attrs.field(factory=Returns)
    finals: Finals = attrs.field(factory=Finals)
    curves: Curves = attrs.field(factory=Curves)


@final
@attrs.define(slots=True, frozen=True)
class Opponents:
    """Opponents of the tournaments filtered with Hero's preflop next to theirs."""

    theirs: tuple[Stage, ...]
    mine: tuple[Stage, ...]
    rivals: Rivals
    showing: Showing
    buyins: tuple[Decimal, ...]
