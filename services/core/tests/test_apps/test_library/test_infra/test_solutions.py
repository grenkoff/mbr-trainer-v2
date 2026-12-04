"""Tests of the solutions library shows to other modules."""

from itertools import starmap
from typing import Final

import pytest

from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.library.logic.queue import Solved
from server.apps.library.models import SolveJob
from server.apps.library.public.solutions import Decision, Solution
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_library.setups import queued

_HAND: Final = 'BR2'
_SOLVED: Final = Solved(
    seats=(1, 0),
    keys=((0,), (0, 1)),
    plays=((1.0, 0.5), (0.25, 0.125)),
    gains=((4.5, 4.0), (3.5, 3.0)),
    folds=(4.0, 3.6),
)
_OVERCALLED: Final = Solved(
    seats=(0, 1),
    keys=_SOLVED.keys,
    plays=_SOLVED.plays,
    gains=_SOLVED.gains,
    folds=_SOLVED.folds,
)


@pytest.mark.django_db
def test_solutions_of_hands_are_shown() -> None:
    queued(_HAND, (9000, 6000))
    queued('BR3', (9000, 6000))
    queue = StoredQueue(StoredOutbox())
    queue.finish(queue.claim()[0], _SOLVED)

    solved = StoredSolutions().solved([_HAND, 'BR3', 'BR4'])

    lines = zip(_SOLVED.keys, _SOLVED.plays, _SOLVED.gains, _SOLVED.folds, strict=True)
    decisions = tuple(starmap(Decision, lines))
    assert solved == (Solution(hand=_HAND, seats=(1, 0), decisions=decisions),)


@pytest.mark.django_db
def test_solution_with_overcalls_is_preferred() -> None:
    setup = queued(_HAND, (9000, 6000)).setup
    SolveJob.objects.create(setup=setup, variant='hrc')
    queue = StoredQueue(StoredOutbox())
    queue.finish(queue.claim()[0], _SOLVED)
    queue.finish(queue.claim()[0], _OVERCALLED)

    solved = StoredSolutions().solved([_HAND])

    assert [solution.seats for solution in solved] == [_OVERCALLED.seats]
