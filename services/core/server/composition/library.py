"""Objects of library, built for the composition root."""

from pathlib import Path

import punq
from django.conf import settings

from server.apps.library.infra.engine import HrcEngine, PushFold
from server.apps.library.infra.progress import StoredJobs
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.thermometer import CpuPackage
from server.apps.library.logic.cooling import Cooling, Drain, Worker
from server.apps.library.logic.usecases.show_library import ShowLibrary
from server.apps.library.logic.usecases.solve_next import SolveNext
from server.common.outbox.outbox import StoredOutbox


def inject(container: punq.Container) -> None:
    """Registers the queue of library and the loop that solves it."""
    queue = StoredQueue(StoredOutbox())
    engine = HrcEngine(settings.SOLVER_PAYOUTS, settings.SOLVER_BOUNTY, PushFold())
    thermometer = CpuPackage(Path(settings.SOLVER_SENSORS))
    limits = (settings.SOLVER_HOTTEST, settings.SOLVER_RESUME)
    cooling = Cooling(
        SolveNext(queue, engine),
        thermometer,
        limits,
        settings.SOLVER_POLL_INTERVAL,
    )
    container.register(Worker, instance=Worker(cooling, queue))
    container.register(Drain, instance=Drain(cooling, queue))
    container.register(
        ShowLibrary,
        instance=ShowLibrary(StoredJobs(), thermometer, limits),
    )
