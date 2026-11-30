"""Tests of the commands that solve the queue of library."""

import io
from typing import Final

import pytest
from django.core.management import call_command

from server.apps.library.models import SolveJob
from tests.signals import Terminating
from tests.test_apps.test_library.setups import queued

_HEADS_UP: Final = (9000, 6000)


@pytest.mark.django_db
def test_worker_solves_the_queue_until_sigterm() -> None:
    job = queued('BR2', _HEADS_UP)

    call_command('solve_queue', stdout=Terminating())

    job.refresh_from_db()
    assert job.status == 'done'


@pytest.mark.django_db
def test_library_is_solved_until_nothing_waits() -> None:
    queued('BR2', _HEADS_UP)
    queued('BR3', (6000, 9000))

    call_command('solve_library', stdout=io.StringIO())

    assert set(SolveJob.objects.values_list('status', flat=True)) == {'done'}
