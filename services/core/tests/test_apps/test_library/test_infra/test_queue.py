"""Tests of the queue of set-ups kept in the database."""

from typing import Final

import pytest

from server.apps.library.infra.queue import StoredQueue
from server.apps.library.logic.queue import Solved
from server.apps.library.models import Solution, SolveJob
from server.apps.library.public.events import SETUP_SOLVED
from server.common.outbox.models import Event
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_library.setups import queued

_HAND: Final = 'BR2'
_SOLVED: Final = Solved(
    seats=(0, 1),
    keys=((0,), (0, 1)),
    plays=((1.0, 0.5), (0.25, 0.125)),
    gains=((4.5, 4.0), (3.5, 3.0)),
    folds=(4.0, 3.6),
)


@pytest.mark.django_db
def test_smallest_tables_are_claimed_first() -> None:
    queued('BR4', (12500, 18000, 9350, 6150))
    queued(_HAND, (9000, 6000))

    claims = StoredQueue(StoredOutbox()).claim()

    assert [claim.stacks for claim in claims] == [(9000, 6000)]
    assert claims[0].blinds == (600, 1200, 150)
    assert SolveJob.objects.get(setup__hand=_HAND).status == 'running'


@pytest.mark.django_db
def test_claim_carries_the_variant_of_its_job() -> None:
    queued(_HAND, (8000, 7000), variant='hrc')

    claims = StoredQueue(StoredOutbox()).claim()

    assert [claim.variant for claim in claims] == ['hrc']


@pytest.mark.django_db
def test_set_ups_without_overcalls_are_claimed_first() -> None:
    queued('BR3', (8000, 7000), variant='hrc')
    queued('BR4', (12500, 18000, 9350, 6150))

    claims = StoredQueue(StoredOutbox()).claim()

    assert [claim.variant for claim in claims] == ['hrc-nooc']


@pytest.mark.django_db
def test_nothing_is_claimed_when_nothing_waits() -> None:
    assert StoredQueue(StoredOutbox()).claim() == ()


@pytest.mark.django_db
def test_solution_is_kept_and_told() -> None:
    queued(_HAND, (9000, 6000))
    queue = StoredQueue(StoredOutbox())

    queue.finish(queue.claim()[0], _SOLVED)

    solution = Solution.objects.get()
    assert (solution.seats, solution.keys, solution.folds) == (
        [0, 1],
        [[0], [0, 1]],
        [4.0, 3.6],
    )
    assert SolveJob.objects.get().status == 'done'
    event = Event.objects.get()
    assert (event.topic, event.payload['hand']) == (SETUP_SOLVED, _HAND)


@pytest.mark.django_db
def test_refused_set_up_keeps_the_reason() -> None:
    queued(_HAND, (9000, 6000))
    queue = StoredQueue(StoredOutbox())

    queue.fail(queue.claim()[0], 'two players are all-in from posting')

    job = SolveJob.objects.get()
    assert (job.status, job.error) == ('failed', 'two players are all-in from posting')


@pytest.mark.django_db
def test_queue_is_empty_only_while_nothing_waits() -> None:
    queue = StoredQueue(StoredOutbox())
    assert queue.empty()

    queued(_HAND, (9000, 6000))

    assert not queue.empty()


@pytest.mark.django_db
def test_half_solved_set_ups_are_queued_again() -> None:
    running = queued(_HAND, (9000, 6000))
    done = queued('BR3', (9000, 6000))
    SolveJob.objects.filter(pk=running.pk).update(status='running')
    SolveJob.objects.filter(pk=done.pk).update(status='done')

    StoredQueue(StoredOutbox()).requeue()

    statuses = dict(SolveJob.objects.values_list('setup__hand', 'status'))
    assert statuses == {_HAND: 'queued', 'BR3': 'done'}
