"""Tests of the jobs of the queue counted in the database."""

from typing import Final

import pytest

from server.apps.library.infra.progress import StoredJobs
from server.apps.library.logic.progress import TableJobs
from server.apps.library.models import SolveJob
from tests.test_apps.test_library.setups import queued

_HEADS_UP: Final = (9000, 6000)


def _ended(hand: str, status: str, seconds: float) -> None:
    """Queues a heads-up set-up and gives its job a status and a time."""
    job = queued(hand, _HEADS_UP)
    SolveJob.objects.filter(pk=job.pk).update(status=status, seconds=seconds)


@pytest.mark.django_db
def test_jobs_are_counted_by_table_size() -> None:
    queued('BR1', _HEADS_UP)
    _ended('BR2', 'running', 99)
    _ended('BR3', 'done', 30)
    _ended('BR4', 'done', 50)
    _ended('BR5', 'failed', 7)
    queued('BR6', (12500, 18000, 9350))

    assert StoredJobs().tables() == (
        TableJobs(players=2, queued=1, running=1, done=2, failed=1, seconds=40),
        TableJobs(players=3, queued=1, running=0, done=0, failed=0, seconds=0),
    )
