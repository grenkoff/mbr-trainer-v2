"""Composition root: builds the use cases of every module with their parts."""

import punq

from server.composition import (
    appearance,
    histories,
    library,
    outbox,
    statistics,
    swings,
    trainer,
    workers,
)


def populate_dependencies(container: punq.Container) -> punq.Container:
    """Registers the objects of every module in the container."""
    appearance.inject(container)
    histories.inject(container)
    library.inject(container)
    outbox.inject(container)
    statistics.inject(container)
    swings.inject(container)
    trainer.inject(container)
    workers.inject(container)
    return container
