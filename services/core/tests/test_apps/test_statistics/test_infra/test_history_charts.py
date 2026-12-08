"""Tests of the hands of histories as the leaks chart them."""

from decimal import Decimal

import pytest

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.statistics.infra.arrivals import HistoryCharts
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE


@pytest.mark.django_db
def test_hands_are_dealt_with_the_cards_seen() -> None:
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())

    deals = HistoryCharts(StoredTournaments()).dealt('200000001')

    dealt = next(one for one in deals if one.table.hand == 'BR1000000001')
    assert (dealt.final, dealt.buyin) == (True, Decimal(25))
    assert (dealt.small_blind, dealt.ante) == (600, 150)
    assert [name for name, _ in dealt.table.seats][1] == 'Hero'
    assert dict(dealt.cards)['c9d0e1f2'] == ('9s', '9c')
    assert dict(dealt.cards)['Hero'] == ('Ah', 'Kd')


@pytest.mark.django_db
def test_one_card_shown_is_unknown() -> None:
    text = HISTORY_FILE.replace('c9d0e1f2: shows [9s 9c]', 'c9d0e1f2: shows [9s]')
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', text.encode())

    deals = HistoryCharts(StoredTournaments()).dealt('200000001')

    dealt = next(one for one in deals if one.table.hand == 'BR1000000001')
    assert not dict(dealt.cards)['c9d0e1f2']
