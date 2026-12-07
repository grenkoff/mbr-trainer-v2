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
_BUYINS: Final = (Decimal(1), Decimal(3))

type Asked = list[Sift]


@final
@attrs.define(slots=True, frozen=True)
class Kept:
    """Spots kept: one tally of Hero under any fields, and the sifts asked."""

    asked: Asked = attrs.field(factory=list)

    def counts(self, sift: Sift, fields: tuple[str, ...]) -> tuple[Count, ...]:
        """Returns Hero's tally keyed by the fields named."""
        self.asked.append(sift)
        key = _SITUATION if len(fields) == len(_SITUATION) else fields
        return (Count(hero=True, key=key, tally=_MINE),)

    def worst(self, sift: Sift) -> tuple[Spot, ...]:
        """Returns Hero's costly fold of ace-king."""
        spots = Charted(deal(*CALLED), (PLAN,)).spots()
        return tuple(spot for spot in spots if spot.hero)

    def waiting(self) -> int:
        """Returns two tournaments waiting."""
        return 2

    def buyins(self) -> tuple[Decimal, ...]:
        """Returns the buy-ins charted."""
        return _BUYINS


def test_report_sums_up_by_group() -> None:
    kept = Kept()
    sift = Sift(final=(True,))

    report = ShowLeaks(kept)(sift)

    names = [name for name, _ in report.breakdowns]
    assert [row.mine for row in report.total] == [_MINE]
    assert names == ['stage', 'buyin', 'players', 'position', 'stack', 'kind']
    assert set(kept.asked) == {sift}


def test_breakdown_is_keyed_by_its_field() -> None:
    _, rows = ShowLeaks(Kept())(Sift()).breakdowns[1]

    assert rows[0].key == ('buyin',)


def test_situations_carry_the_costliest_hands() -> None:
    situations = ShowLeaks(Kept())(Sift()).situations

    assert [row.key for row in situations] == [_SITUATION]
    assert [spot.cards for spot in situations[0].worst] == ['AKs']


def test_report_tells_the_queue_and_buyins() -> None:
    report = ShowLeaks(Kept())(Sift())

    assert report.waiting == 2
    assert report.buyins == _BUYINS
