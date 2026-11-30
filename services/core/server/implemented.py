"""Composition root: builds the use cases of every module with their parts."""

import punq

from server.composition import appearance, histories, library, outbox, trainer


def populate_dependencies(container: punq.Container) -> punq.Container:
    """Registers the objects of every module in the container."""
    appearance.inject(container)
    histories.inject(container)
    library.inject(container)
    outbox.inject(container)
    trainer.inject(container)
    return container
