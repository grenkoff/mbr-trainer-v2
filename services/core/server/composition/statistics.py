"""Objects of the statistics, built for the composition root."""

import punq

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.charts import StoredCharts
from server.apps.statistics.infra.decisions import ScoredDecisions
from server.apps.statistics.infra.swings import StoredSwings, SwungTournaments
from server.apps.statistics.infra.tournaments import (
    HistoriesTournaments,
    RivalTournaments,
)
from server.apps.statistics.logic.usecases.show_leaks import ShowLeaks
from server.apps.statistics.logic.usecases.show_mistakes import (
    ShowMistake,
    ShowMistakes,
)
from server.apps.statistics.logic.usecases.show_opponents import ShowOpponents
from server.apps.statistics.logic.usecases.show_stats import ShowStats


def inject(container: punq.Container) -> None:
    """Registers the use cases of the statistics."""
    kept = HistoriesTournaments(StoredTournaments())
    tournaments = SwungTournaments(kept, StoredSwings())
    container.register(ShowStats, instance=ShowStats(tournaments))
    decisions = ScoredDecisions(StoredTournaments(), StoredSolutions())
    container.register(ShowMistakes, instance=ShowMistakes(decisions))
    container.register(ShowMistake, instance=ShowMistake(decisions))
    rivals = RivalTournaments(StoredTournaments(), StoredSolutions())
    container.register(ShowOpponents, instance=ShowOpponents(rivals))
    container.register(ShowLeaks, instance=ShowLeaks(StoredCharts()))
