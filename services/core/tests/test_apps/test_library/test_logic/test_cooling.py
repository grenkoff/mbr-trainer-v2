"""Tests of the loop that solves while the CPU is cool enough."""

from typing import Final

from server.apps.library.logic.cooling import Cooling, Emptied, Worker
from tests.test_apps.test_library.loop import (
    REQUEUE,
    SOLVE,
    WAIT,
    Left,
    Log,
    Readings,
    StopAfter,
    Work,
)

_LIMITS: Final = (80, 75)


def test_hot_cpu_pauses_until_it_is_cool_again() -> None:
    log = Log()
    readings = Readings([85, 78, 74])
    cooling = Cooling(Work(log, 1), readings, _LIMITS, 1)

    cooling.run(StopAfter(log, 3))

    assert log.steps == [WAIT, WAIT, SOLVE, WAIT]


def test_stop_comes_between_two_set_ups() -> None:
    log = Log()
    readings = Readings([99], sensor=False)
    cooling = Cooling(Work(log, 2), readings, _LIMITS, 1)

    cooling.run(StopAfter(log, 1))

    assert log.steps == [SOLVE, WAIT]


def test_empty_queue_ends_the_run_after_a_pause() -> None:
    log = Log()
    work = Work(log, 2)
    cooling = Cooling(work, Readings([85, 74]), _LIMITS, 1)

    cooling.run(Emptied(work, StopAfter(log, 9)))

    assert log.steps == [WAIT, SOLVE, WAIT, SOLVE]


def test_worker_requeues_what_was_left_first() -> None:
    log = Log()
    cooling = Cooling(Work(log, 1), Readings([]), _LIMITS, 1)

    Worker(cooling, Left(log)).run(StopAfter(log, 1))

    assert log.steps == [REQUEUE, SOLVE, WAIT]
