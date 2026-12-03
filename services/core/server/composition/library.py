"""Objects of library, built for the composition root."""

from pathlib import Path

import punq
from django.conf import settings

from server.apps.library.infra.progress import StoredJobs
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.infra.thermometer import CpuPackage
from server.apps.library.logic.cooling import Drain, Worker
from server.apps.library.logic.usecases.show_library import ShowLibrary
from server.common.outbox.outbox import StoredOutbox
from server.composition.solving import Solving


def inject(container: punq.Container) -> None:
    """Registers the queue of library and the loops that solve it."""
    queue = StoredQueue(StoredOutbox())
    thermometer = CpuPackage(Path(settings.SOLVER_SENSORS))
    limits = (settings.SOLVER_HOTTEST, settings.SOLVER_RESUME)
    solving = Solving(queue, thermometer, limits)
    container.register(Worker, factory=solving.worker)
    container.register(Drain, factory=solving.drain)
    container.register(
        ShowLibrary,
        instance=ShowLibrary(StoredJobs(), thermometer, limits),
    )
