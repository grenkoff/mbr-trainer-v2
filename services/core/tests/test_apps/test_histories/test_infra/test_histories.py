"""Tests of the hand histories kept in the database."""

import msgspec
import pytest

from server.apps.histories import models
from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.batch import ImportReport
from server.apps.histories.logic.hand_text import HandText
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.histories.public.events import HISTORIES_IMPORTED
from server.apps.histories.public.hands import Hand
from server.common.outbox.models import Event
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import FORCED, HISTORY_FILE, SUMMARY

_HANDS = 'hands.txt'
_TOURNAMENT = '200000001'


@pytest.fixture
def imported(db: None) -> ImportUpload:
    """Imports uploads into the tables of histories."""
    return ImportUpload(StoredHistories(StoredOutbox()))


def test_upload_reports_what_is_new(imported: ImportUpload) -> None:
    report = imported(_HANDS, HISTORY_FILE.encode())

    assert report == ImportReport(
        name=_HANDS,
        files=1,
        hands=3,
        setups=2,
        tournaments=1,
    )


def test_summary_completes_its_tournament(imported: ImportUpload) -> None:
    imported(_HANDS, HISTORY_FILE.encode())

    first = imported('summary.txt', SUMMARY.encode())
    second = imported('again.txt', SUMMARY.replace('2nd', '3rd').encode())

    assert (first.summaries, first.tournaments) == (1, 0)
    assert second.summaries == 0


def test_same_file_again_is_a_duplicate(imported: ImportUpload) -> None:
    imported(_HANDS, HISTORY_FILE.encode())

    report = imported('copy.txt', HISTORY_FILE.encode())

    assert report == ImportReport(name='copy.txt', duplicate=True)


def test_hands_kept_before_are_skipped(imported: ImportUpload) -> None:
    imported(_HANDS, HISTORY_FILE.encode())

    report = imported('more.txt', f'{HISTORY_FILE}\n\n{FORCED}'.encode())

    assert (report.hands, report.setups, report.tournaments) == (1, 1, 0)


def test_upload_tells_other_modules_its_facts(imported: ImportUpload) -> None:
    imported(_HANDS, HISTORY_FILE.encode())
    imported('summary.txt', SUMMARY.encode())

    events = list(Event.objects.order_by('id'))

    assert {event.topic for event in events} == {HISTORIES_IMPORTED}
    assert len(events) == 2
    payload = events[0].payload
    assert payload['tournaments'] == [_TOURNAMENT]
    assert [setup['hand'] for setup in payload['setups']] == [
        'BR1000000001',
        'BR1000000002',
    ]
    assert events[1].payload['setups'] == []


def test_upload_keeps_every_hand_as_read(imported: ImportUpload) -> None:
    imported(_HANDS, HISTORY_FILE.encode())

    kept = models.Hand.objects.order_by('number').values_list('raw', 'parsed')

    reading = msgspec.msgpack.Decoder(Hand)
    read = [reading.decode(parsed) for _, parsed in kept if parsed]
    assert read == [HandText(raw).hand() for raw, _ in kept]
