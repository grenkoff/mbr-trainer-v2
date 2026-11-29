"""Composition root: builds the use cases of every module with their parts."""

import punq

from server.composition import appearance, histories, outbox


def populate_dependencies(container: punq.Container) -> punq.Container:
    """Registers the objects of every module in the container."""
    appearance.inject(container)
    histories.inject(container)
    outbox.inject(container)
    return container
