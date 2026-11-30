"""Objects of the statistics, built for the composition root."""

import punq

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.statistics.infra.tournaments import HistoriesTournaments
from server.apps.statistics.logic.usecases.show_stats import ShowStats


def inject(container: punq.Container) -> None:
    """Registers the use cases of the statistics."""
    tournaments = HistoriesTournaments(StoredTournaments())
    container.register(ShowStats, instance=ShowStats(tournaments))
