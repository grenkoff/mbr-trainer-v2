"""Worker that computes the swings of the tournaments, built for the root."""

import punq

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.statistics.infra.deals import HistoryDeals
from server.apps.statistics.infra.runouts import SolverRunouts
from server.apps.statistics.infra.swings import StoredSwings
from server.apps.statistics.logic.usecases.swing_next import SwingNext
from server.apps.statistics.logic.worth import Worth


def inject(container: punq.Container) -> None:
    """Registers the use case that computes the swings of a tournament waiting."""
    deals = HistoryDeals(StoredTournaments())
    swinging = SwingNext(StoredSwings(), deals, SolverRunouts(), Worth())
    container.register(SwingNext, instance=swinging)
