"""Tests of the spots of push/fold kept and summed up in SQL."""

from decimal import Decimal
from typing import Final

import pytest

from server.apps.statistics.infra.charts import StoredCharts
from server.apps.statistics.logic.charting import Charted, Spot
from server.apps.statistics.logic.leaks import Sift
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal

_TOURNAMENT: Final = '200000001'

pytestmark = pytest.mark.django_db


def _spots() -> tuple[Spot, ...]:
    """Returns the spots of a shove of v1 that Hero folds to and v2 calls."""
    return Charted(deal(*CALLED), (PLAN,)).spots()


def test_spots_are_summed_by_the_fields_asked() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    counts = StoredCharts().counts(Sift(), ('position',))

    tallies = {count.key[0]: count for count in counts}
    hero = tallies['SB'].tally
    heroes = [tallies[seat].hero for seat in ('BTN', 'SB', 'BB')]
    assert heroes == [False, True, False]
    assert (hero.decisions, hero.plays) == (1, 0)
    assert (hero.judged, hero.mistakes) == (1, 1)
    assert (hero.tight, hero.share) == pytest.approx((0.3, 0.5))


def test_opponents_lose_only_with_cards_shown() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    counts = StoredCharts().counts(Sift(), ('position',))

    tallies = {count.key[0]: count.tally for count in counts}
    caller = tallies['BB']
    assert (caller.plays, caller.loose) == pytest.approx((1, 0.2))
    assert tallies['BTN'].judged == 0


def test_spots_are_summed_in_total_and_by_stage() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    total = StoredCharts().counts(Sift(), ())
    stage = StoredCharts().counts(Sift(), ('stage', 'stack'))

    decided = sorted((count.hero, count.tally.decisions) for count in total)
    assert decided == [(False, 2), (True, 1)]
    assert {count.key for count in stage} == {('True', '20-30bb'), ('True', '8-12bb')}


def test_sift_keeps_the_spots_asked() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())
    kept = Sift(final=(True,), players=(3,), stack=('8-12bb',))

    assert len(StoredCharts().counts(kept, ('position',))) == 1
    assert StoredCharts().counts(Sift(buyin=(Decimal(25),)), ())
    assert not StoredCharts().counts(Sift(buyin=(Decimal(3),)), ())


def test_charting_again_replaces_the_spots() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())
    StoredCharts().keep(_TOURNAMENT, _spots())

    total = StoredCharts().counts(Sift(), ())

    assert sum(count.tally.decisions for count in total) == 3


def test_costly_spots_come_back_with_the_buyins() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    assert StoredCharts().worst(Sift()) == (_spots()[1],)
    assert StoredCharts().buyins() == (Decimal(25),)
