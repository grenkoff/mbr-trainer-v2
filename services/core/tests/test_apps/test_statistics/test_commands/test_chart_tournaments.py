"""Tests of the command that charts the push/fold of the tournaments waiting."""

import pytest
from django.core.management import call_command

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.statistics.models import Chart, Spot
from server.common.outbox.outbox import StoredOutbox
from tests.signals import Terminating
from tests.test_apps.test_histories.samples import HISTORY_FILE


@pytest.mark.django_db
def test_worker_charts_the_tournaments_uploaded() -> None:
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    call_command('relay_events', stdout=Terminating())

    call_command('chart_tournaments', stdout=Terminating())

    charts = Chart.objects.values_list('tournament', 'stale')
    assert list(charts) == [('200000001', False)]
    assert Spot.objects.filter(hero=True, hand='BR1000000001').exists()
