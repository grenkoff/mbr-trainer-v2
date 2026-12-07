"""Tests of the use case that shows where Hero loses chip EV."""

from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.charting import Charted, Spot
from server.apps.statistics.logic.leaks import Count, Sift, Tally
from server.apps.statistics.logic.usecases.show_leaks import ShowLeaks
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal

_SITUATION: Final = ('3', 'SB', 'BTN', 'call', 'BTN')
_MINE: Final = Tally(decisions=1, judged=1, mistakes=1, tight=0.3)


@final
@attrs.define(slots=True, frozen=True)
class Kept:
    """Spots kept: one tally of Hero under any fields, and the sifts asked."""

    asked: list[tuple[Sift, tuple[str, ...]]] = attrs.field(factory=list)

    def counts(self, sift: Sift, fields: tuple[str, ...]) -> tuple[Count, ...]:
        """Returns Hero's tally keyed by the fields named."""
        self.asked.append((sift, fields))
        key = _SITUATION if len(fields) == len(_SITUATION) else fields
        return (Count(True, key, _MINE),)

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costly fold of ace-king."""
        spots = Charted(deal(*CALLED), (PLAN,)).spots()
        return tuple(spot for spot in spots if spot.hero)

    def waiting(self) -> int:
        """Returns two tournaments waiting."""
        return 2

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns the buy-ins charted."""
        return (Decimal(1), Decimal(3))


def test_report_sums_up_in_total_by_group_and_by_situation() -> None:
    kept = Kept()
    sift = Sift(final=(True,))

    report = ShowLeaks(kept)(sift)

    assert [row.mine for row in report.total] == [_MINE]
    assert [name for name, _ in report.breakdowns] == [
        'stage',
        'buyin',
        'players',
        'position',
        'stack',
        'kind',
    ]
    assert report.breakdowns[1][1][0].key == ('buyin',)
    assert {asked for asked, _ in kept.asked} == {sift}


def test_situations_carry_heros_costliest_hands() -> None:
    report = ShowLeaks(Kept())(Sift())

    assert [row.key for row in report.situations] == [_SITUATION]
    assert [spot.cards for spot in report.situations[0].worst] == ['AKs']


def test_report_tells_the_queue_and_the_buyins() -> None:
    report = ShowLeaks(Kept())(Sift())

    assert (report.waiting, report.buyins) == (2, (Decimal(1), Decimal(3)))
