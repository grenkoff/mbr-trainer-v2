"""Tests of the solutions library shows to other modules."""

from typing import Final

import pytest

from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.library.logic.queue import Solved
from server.apps.library.public.solutions import Decision, Solution
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_library.setups import queued

_SOLVED: Final = Solved(
    seats=(1, 0),
    keys=((0,), (0, 1)),
    plays=((1.0, 0.5), (0.25, 0.125)),
    gains=((4.5, 4.0), (3.5, 3.0)),
    folds=(4.0, 3.6),
)


@pytest.mark.django_db
def test_solutions_of_hands_are_shown() -> None:
    queued('BR2', (9000, 6000))
    queued('BR3', (9000, 6000))
    queue = StoredQueue(StoredOutbox())
    queue.finish(queue.claim()[0], _SOLVED)

    solved = StoredSolutions().solved(['BR2', 'BR3', 'BR4'])

    assert solved == (
        Solution(
            hand='BR2',
            seats=(1, 0),
            decisions=(
                Decision(key=(0,), plays=(1.0, 0.5), gains=(4.5, 4.0), fold=4.0),
                Decision(key=(0, 1), plays=(0.25, 0.125), gains=(3.5, 3.0), fold=3.6),
            ),
        ),
    )
