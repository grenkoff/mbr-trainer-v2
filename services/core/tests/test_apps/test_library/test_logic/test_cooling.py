"""Tests of the loop that solves while the CPU is cool enough."""

from typing import Final

from server.apps.library.logic.cooling import Cooling, Emptied, Worker
from tests.test_apps.test_library import loop

_LIMITS: Final = (80, 75)


def test_hot_cpu_pauses_until_it_is_cool_again() -> None:
    log = loop.Log()
    readings = loop.Readings([78, 80, 76, 75])
    cooling = Cooling(loop.Work(log, 2), readings, _LIMITS, 1)

    cooling.run(loop.StopAfter(log, 5))

    assert log.steps == [
        loop.SOLVE,
        loop.CHECK,
        loop.WAIT,
        loop.WAIT,
        loop.SOLVE,
        loop.CHECK,
        loop.WAIT,
    ]


def test_stop_comes_between_two_set_ups() -> None:
    log = loop.Log()
    readings = loop.Readings([99], sensor=False)
    cooling = Cooling(loop.Work(log, 2), readings, _LIMITS, 1)

    cooling.run(loop.StopAfter(log, 1))

    assert log.steps == [loop.SOLVE, loop.CHECK]


def test_empty_queue_ends_the_run_after_a_pause() -> None:
    log = loop.Log()
    work = loop.Work(log, 2)
    cooling = Cooling(work, loop.Readings([85, 74]), _LIMITS, 1)

    cooling.run(Emptied(work, loop.StopAfter(log, 9)))

    assert log.steps == [loop.WAIT, loop.SOLVE, loop.CHECK, loop.SOLVE]


def test_worker_requeues_what_was_left_first() -> None:
    log = loop.Log()
    work = loop.Work(log, 1)
    cooling = Cooling(work, loop.Readings([]), _LIMITS, 1)
    worker = Worker(cooling, loop.Left(log))

    worker.run(loop.StopAfter(log, 1))

    assert log.steps == [loop.REQUEUE, loop.SOLVE, loop.CHECK]
