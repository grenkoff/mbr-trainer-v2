"""Tests of the statistics read from histories and the page that shows them."""

import datetime as dt
from http import HTTPStatus
from typing import Final

import pytest
from django.test import Client
from django.urls import reverse

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.statistics.infra.tournaments import HistoriesTournaments
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE, SUMMARY

_UPLOADED: Final = 'uploaded'
_PAGE: Final = reverse('statistics:stats')
_STARTED: Final = dt.datetime(2026, 10, 18, 19, 20, tzinfo=dt.UTC)
_TILE: Final = '<dt class="ds-muted">Турниров</dt> <dd class="font-heading text-xl'


@pytest.fixture
def uploaded(db: None) -> None:
    """Uploads the hands and the summary of a tournament."""
    imported = ImportUpload(StoredHistories(StoredOutbox()))
    imported('hands.txt', HISTORY_FILE.encode())
    imported('summary.txt', SUMMARY.encode())


@pytest.mark.usefixtures(_UPLOADED)
def test_tournaments_are_read_through_histories() -> None:
    played = HistoriesTournaments(StoredTournaments()).played()

    tournament = played[0]
    assert tournament.started == _STARTED
    finish = tournament.finish[0]
    assert (finish.place, finish.final) == (2, True)
    assert [seen.position for seen in tournament.seen] == ['BTN', 'BTN', 'SB']
    shoves = [move.all_in for move in tournament.seen[1].moves]
    assert shoves == [False, True, False, True]


@pytest.mark.usefixtures(_UPLOADED)
def test_stats_leave_the_opponents_out() -> None:
    played = HistoriesTournaments(StoredTournaments()).played()

    assert played[0].others == ()


@pytest.mark.usefixtures(_UPLOADED)
def test_stats_page_shows_results_and_preflop(client: Client) -> None:
    response = client.get(_PAGE)

    assert response.status_code == HTTPStatus.OK
    page = ' '.join(response.content.decode().split())
    assert f'{_TILE} font-semibold">1</dd>' in page
    assert 'Префлоп: Финальный стол' in page
    assert '<td>BTN</td> <td>1</td>' in page


@pytest.mark.usefixtures(_UPLOADED)
def test_stats_page_charts_the_results(client: Client) -> None:
    page = client.get(_PAGE).content.decode()

    assert 'Результат, BI нарастающим итогом' in page
    assert page.count('<polyline') == 6


@pytest.mark.usefixtures(_UPLOADED)
def test_stats_page_filters_by_dates_and_buyin(client: Client) -> None:
    before = client.get(_PAGE, {'last': '2026-10-17'}).content.decode()
    dear = client.get(_PAGE, {'buyin': '25.00'}).content.decode()

    assert 'Раздач нет' in before
    assert 'нарастающим итогом' not in before
    assert 'Префлоп: Rush' in dear
