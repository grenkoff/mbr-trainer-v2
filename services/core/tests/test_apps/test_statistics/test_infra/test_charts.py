"""Tests of the spots of push/fold kept in the tables of statistics."""

from decimal import Decimal
from typing import Final
from uuid import uuid7

import msgspec
import pytest

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.histories.public.events import HistoriesImported
from server.apps.statistics.infra.charts import HistoryCharts, StaleCharts, StoredCharts
from server.apps.statistics.logic.charting import Charted, Spot
from server.apps.statistics.logic.leaks import Count, Sift
from server.common.outbox.outbox import StoredOutbox
from server.common.outbox.relay import Envelope
from tests.test_apps.test_histories.samples import HISTORY_FILE
from tests.test_apps.test_statistics.charted import CALLED, PLAN, deal

_TOURNAMENT: Final = '200000001'


def _imported() -> None:
    """Delivers the fact of an upload of hands of the tournament."""
    fact = HistoriesImported(id=uuid7(), tournaments=(_TOURNAMENT,), setups=())
    StaleCharts().receive(Envelope(fact.id, msgspec.to_builtins(fact)))


def _spots() -> tuple[Spot, ...]:
    """Returns the spots of a shove of v1 that Hero folds to and v2 calls."""
    return Charted(deal(*CALLED), (PLAN,)).spots()


def _summed(counts: tuple[Count, ...]) -> dict[tuple[str, ...], tuple[object, ...]]:
    """Returns who decided, how often, the mistakes and the loss of every key."""
    return {
        count.key: (
            count.hero,
            count.tally.decisions,
            count.tally.plays,
            count.tally.judged,
            count.tally.mistakes,
            round(count.tally.tight, 6),
            round(count.tally.loose, 6),
            round(count.tally.share, 6),
        )
        for count in counts
    }


@pytest.mark.django_db
def test_imported_tournament_waits_until_charted() -> None:
    _imported()
    waiting = (StoredCharts().stale(), StoredCharts().waiting())
    StoredCharts().keep(_TOURNAMENT, _spots())

    assert waiting == ((_TOURNAMENT,), 1)
    assert (StoredCharts().stale(), StoredCharts().waiting()) == ((), 0)


@pytest.mark.django_db
def test_spots_are_summed_by_the_fields_asked() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    counts = StoredCharts().counts(Sift(), ('position',))

    assert _summed(counts) == {
        ('BTN',): (False, 1, 1, 0, 0, 0, 0, 0.5),
        ('SB',): (True, 1, 0, 1, 1, 0.3, 0, 0.5),
        ('BB',): (False, 1, 1, 1, 1, 0, 0.2, 0.5),
    }


@pytest.mark.django_db
def test_spots_are_summed_in_total_and_by_stage() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    total = StoredCharts().counts(Sift(), ())
    stage = StoredCharts().counts(Sift(), ('stage', 'stack'))

    assert sorted((count.hero, count.tally.decisions) for count in total) == [
        (False, 2),
        (True, 1),
    ]
    assert {count.key for count in stage} == {('True', '20-30bb'), ('True', '8-12bb')}


@pytest.mark.django_db
def test_sift_keeps_the_spots_asked() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())
    kept = Sift(final=(True,), buyin=(Decimal(25),), players=(3,), stack=('8-12bb',))

    assert len(StoredCharts().counts(kept, ('position',))) == 1
    assert not StoredCharts().counts(Sift(buyin=(Decimal(3),)), ())


@pytest.mark.django_db
def test_charting_again_replaces_the_spots() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())
    StoredCharts().keep(_TOURNAMENT, _spots())

    total = StoredCharts().counts(Sift(), ())

    assert sum(count.tally.decisions for count in total) == 3


@pytest.mark.django_db
def test_heros_costly_spots_come_back_with_the_buyins() -> None:
    StoredCharts().keep(_TOURNAMENT, _spots())

    assert StoredCharts().worst(Sift()) == (_spots()[1],)
    assert StoredCharts().buyins() == (Decimal(25),)


@pytest.mark.django_db
def test_hands_of_a_tournament_are_dealt_with_the_cards_seen() -> None:
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())

    deals = HistoryCharts(StoredTournaments()).dealt(_TOURNAMENT)
    dealt = next(one for one in deals if one.table.hand == 'BR1000000001')

    assert (dealt.final, dealt.buyin, dealt.small_blind, dealt.ante) == (
        True,
        Decimal(25),
        600,
        150,
    )
    assert [name for name, _ in dealt.table.seats][1] == 'Hero'
    assert dict(dealt.cards)['c9d0e1f2'] == ('9s', '9c')
    assert dict(dealt.cards)['Hero'] == ('Ah', 'Kd')
