"""Relay of the outbox with the subscribers of every topic."""

import punq

from server.apps.histories.public.events import HISTORIES_IMPORTED
from server.apps.library.infra.setups import QueuedSetups
from server.apps.library.public.events import SETUP_SOLVED
from server.apps.statistics.infra.arrivals import StaleCharts
from server.apps.statistics.infra.digests import SolvedDigests, StaleDigests
from server.apps.statistics.infra.swings import StaleSwings
from server.apps.trainer.infra.setups import KeptSetups
from server.common.outbox.relay import Relay


def inject(container: punq.Container) -> None:
    """Registers the relay with the subscribers of every topic."""
    container.register(
        Relay,
        instance=Relay({
            HISTORIES_IMPORTED: (
                QueuedSetups(),
                StaleSwings(),
                StaleCharts(),
                StaleDigests(),
                KeptSetups(),
            ),
            SETUP_SOLVED: (SolvedDigests(),),
        }),
    )
