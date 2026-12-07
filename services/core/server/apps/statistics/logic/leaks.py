"""Hero's push/fold summed up by situation, next to the opponents and chip EV."""

import operator
from collections.abc import Sequence
from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.charting import Spot

_SHOWN: Final = 5


@final
@attrs.define(slots=True, frozen=True)
class Sift:
    """Spots to sum up: stage, buy-in, table size and stack; any when empty."""

    final: tuple[bool, ...] = ()
    buyin: tuple[Decimal, ...] = ()
    players: tuple[int, ...] = ()
    stack: tuple[str, ...] = ()


@final
@attrs.define(slots=True, frozen=True)
class Tally:
    """Push/fold decisions: answers, the share the equilibrium plays, the loss in bb."""

    decisions: int = 0
    plays: int = 0
    share: float = 0
    others: int = 0
    judged: int = 0
    mistakes: int = 0
    tight: float = 0
    loose: float = 0

    def __add__(self, other: Tally) -> Tally:
        """Returns the sums of both tallies."""
        return Tally(
            decisions=self.decisions + other.decisions,
            plays=self.plays + other.plays,
            share=self.share + other.share,
            others=self.others + other.others,
            judged=self.judged + other.judged,
            mistakes=self.mistakes + other.mistakes,
            tight=self.tight + other.tight,
            loose=self.loose + other.loose,
        )

    def played(self) -> float:
        """Returns the share of the decisions played."""
        return self.plays / max(self.decisions, 1)

    def equilibrium(self) -> float:
        """Returns the share of the same spots the chip EV equilibrium plays."""
        return self.share / max(self.decisions, 1)

    def loss(self) -> float:
        """Returns the chip EV lost in bb, too tight and too loose."""
        return self.tight + self.loose

    def each(self) -> float:
        """Returns the chip EV lost per decision with the cards known, in bb."""
        return self.loss() / max(self.judged, 1)


@final
@attrs.define(slots=True, frozen=True)
class Count:
    """Tally of the decisions of Hero or of the opponents under one key."""

    hero: bool
    key: tuple[str, ...]
    tally: Tally


@final
@attrs.define(slots=True, frozen=True)
class Row:
    """Situation or group: Hero's tally, the opponents', Hero's costliest hands."""

    key: tuple[str, ...]
    mine: Tally
    theirs: Tally
    worst: tuple[Spot, ...] = ()


@final
@attrs.define(slots=True, frozen=True)
class Leaks:
    """Counts of Hero and the opponents, paired by key."""

    _counts: Sequence[Count]

    def rows(self) -> tuple[Row, ...]:
        """Returns the keys Hero met, the costliest for Hero first."""
        keys = dict.fromkeys(count.key for count in self._counts)
        rows = (
            Row(key, self._summed(key, hero=True), self._summed(key, hero=False))
            for key in keys
        )
        met = [row for row in rows if row.mine.decisions or row.mine.others]
        return tuple(sorted(met, key=lambda row: row.mine.loss(), reverse=True))

    def _summed(self, key: tuple[str, ...], *, hero: bool) -> Tally:
        """Returns the tally of Hero or of the opponents under a key."""
        tallies = (
            count.tally
            for count in self._counts
            if count.key == key and count.hero is hero
        )
        return sum(tallies, Tally())


@final
@attrs.define(slots=True, frozen=True)
class Worst:
    """Hero's costliest hands, to be shown under their situations."""

    _spots: Sequence[Spot]

    def attached(self, rows: Sequence[Row]) -> tuple[Row, ...]:
        """Returns the rows of situations with Hero's costliest hands of each."""
        costly = sorted(
            (spot for spot in self._spots if spot.hero and spot.loss > 0),
            key=operator.attrgetter('loss'),
            reverse=True,
        )
        return tuple(
            attrs.evolve(
                row,
                worst=tuple(
                    [spot for spot in costly if situation(spot) == row.key][:_SHOWN],
                ),
            )
            for row in rows
        )


def situation(spot: Spot) -> tuple[str, ...]:
    """Returns the situation of a spot: players, position, leader, kind, shover."""
    return (str(spot.players), spot.position, spot.leader, spot.kind, spot.versus)
