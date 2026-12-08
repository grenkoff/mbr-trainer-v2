"""Tests of the command that sums up the tournaments waiting."""

import pytest
from django.core.management import call_command

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.statistics.infra.digests import StoredDigests
from server.apps.statistics.models import Digest
from server.common.outbox.outbox import StoredOutbox
from tests.signals import Terminating
from tests.test_apps.test_histories.samples import HISTORY_FILE


@pytest.mark.django_db
def test_worker_sums_up_the_tournaments_uploaded() -> None:
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    call_command('relay_events', stdout=Terminating())

    call_command('digest_tournaments', stdout=Terminating())

    digests = Digest.objects.values_list('tournament', 'stale')
    assert list(digests) == [('200000001', False)]
    assert len(StoredDigests().scouted()) == 1
