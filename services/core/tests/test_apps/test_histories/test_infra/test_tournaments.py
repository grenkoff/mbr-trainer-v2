"""Tests of the tournaments histories show to other modules."""

from decimal import Decimal
from typing import Final

import pytest

from server.apps.histories import models
from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE, POSTFLOP, SUMMARY

_SECOND: Final = '200000002'
_NUMBERS: Final = ('RC1000000004', 'BR1000000001', 'BR1000000002')
_KEPT: Final = 'kept.txt'


@pytest.fixture
def imported(db: None) -> ImportUpload:
    """Imports uploads into the tables of histories."""
    return ImportUpload(StoredHistories(StoredOutbox()))


def test_tournament_holds_its_hands_in_order(imported: ImportUpload) -> None:
    imported('hands.txt', HISTORY_FILE.encode())

    played = StoredTournaments().played()

    assert [tournament.tournament for tournament in played] == ['200000001']
    numbers = [hand.number for hand in played[0].hands]
    assert numbers == list(_NUMBERS)
    assert played[0].hands[1].cards == ('Ah', 'Kd')
    assert played[0].summary == ()


def test_one_tournament_is_read_by_its_number(imported: ImportUpload) -> None:
    imported('hands.txt', HISTORY_FILE.encode())
    imported('more.txt', POSTFLOP.encode())

    found = StoredTournaments().tournament(_SECOND)

    assert [one.tournament for one in found] == [_SECOND]
    assert {hand.tournament for one in found for hand in one.hands} == {_SECOND}
    assert not StoredTournaments().tournament('9')


def test_tournament_holds_its_summary(imported: ImportUpload) -> None:
    imported('hands.txt', HISTORY_FILE.encode())
    imported('more.txt', POSTFLOP.encode())
    imported('summary.txt', SUMMARY.encode())

    played = StoredTournaments().played()

    first, second = played
    summary = first.summary[0]
    assert (summary.place, summary.received) == (2, Decimal('75.6'))
    assert (second.tournament, second.summary) == ('200000002', ())


def test_hands_are_given_as_kept(imported: ImportUpload) -> None:
    imported(_KEPT, HISTORY_FILE.encode())
    models.Hand.objects.update(raw=POSTFLOP)

    played = StoredTournaments().played()

    assert [hand.number for hand in played[0].hands] == list(_NUMBERS)


def test_hands_kept_unread_are_read_from_text(imported: ImportUpload) -> None:
    imported(_KEPT, HISTORY_FILE.encode())
    models.Hand.objects.update(parsed=None)

    played = StoredTournaments().played()

    assert [hand.number for hand in played[0].hands] == list(_NUMBERS)
