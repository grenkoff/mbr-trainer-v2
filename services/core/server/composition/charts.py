"""Worker that charts the push/fold of the tournaments, built for the root."""

import punq
from django.conf import settings

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.statistics.infra.arrivals import HistoryCharts
from server.apps.statistics.infra.charts import StoredCharts
from server.apps.statistics.infra.chips import SolverChips
from server.apps.statistics.logic.usecases.chart_next import ChartNext


def inject(container: punq.Container) -> None:
    """Registers the use case that charts a tournament waiting in chip EV."""
    charting = ChartNext(
        StoredCharts(),
        HistoryCharts(StoredTournaments()),
        SolverChips(settings.STATISTICS_CHART_THREADS),
    )
    container.register(ChartNext, instance=charting)
