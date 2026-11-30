"""Tests of the queue of set-ups kept in the database."""

from typing import Final

import pytest

from server.apps.library.infra.queue import StoredQueue
from server.apps.library.logic.queue import Solved
from server.apps.library.models import Setup, Solution, SolveJob
from server.apps.library.public.events import SETUP_SOLVED
from server.common.outbox.models import Event
from server.common.outbox.outbox import StoredOutbox

_HAND: Final = 'BR2'
_SOLVED: Final = Solved(
    seats=(0, 1),
    keys=((0,), (0, 1)),
    plays=((1.0, 0.5), (0.25, 0.125)),
    gains=((4.5, 4.0), (3.5, 3.0)),
    folds=(4.0, 3.6),
)


def _queued(hand: str, stacks: list[int]) -> SolveJob:
    """Queues a set-up of the hand."""
    setup = Setup.objects.create(
        hand=hand,
        tournament='200000001',
        players=len(stacks),
        level=10,
        small_blind=600,
        big_blind=1200,
        ante=150,
        stacks=stacks,
        forced=False,
    )
    return SolveJob.objects.create(setup=setup, variant='hrc-nooc')


@pytest.mark.django_db
def test_smallest_tables_are_claimed_first() -> None:
    _queued('BR4', [12500, 18000, 9350, 6150])
    _queued(_HAND, [9000, 6000])

    claims = StoredQueue(StoredOutbox()).claim()

    assert [claim.stacks for claim in claims] == [(9000, 6000)]
    assert claims[0].blinds == (600, 1200, 150)
    assert SolveJob.objects.get(setup__hand=_HAND).status == 'running'


@pytest.mark.django_db
def test_nothing_is_claimed_when_nothing_waits() -> None:
    assert StoredQueue(StoredOutbox()).claim() == ()


@pytest.mark.django_db
def test_solution_is_kept_and_told() -> None:
    _queued(_HAND, [9000, 6000])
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
    _queued(_HAND, [9000, 6000])
    queue = StoredQueue(StoredOutbox())

    queue.fail(queue.claim()[0], 'two players are all-in from posting')

    job = SolveJob.objects.get()
    assert (job.status, job.error) == ('failed', 'two players are all-in from posting')


@pytest.mark.django_db
def test_queue_is_empty_only_while_nothing_waits() -> None:
    queue = StoredQueue(StoredOutbox())
    assert queue.empty()

    _queued(_HAND, [9000, 6000])

    assert not queue.empty()
