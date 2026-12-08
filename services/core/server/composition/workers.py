"""Workers that chart the push/fold and sum up the tournaments, built for the root."""

import punq
from django.conf import settings

from server.apps.histories.infra.tournaments import StoredTournaments
from server.apps.library.infra.solutions import StoredSolutions
from server.apps.statistics.infra.arrivals import HistoryCharts
from server.apps.statistics.infra.charts import StoredCharts
from server.apps.statistics.infra.chips import SolverChips
from server.apps.statistics.infra.digests import StoredDigests
from server.apps.statistics.infra.scouts import HistoryDigests
from server.apps.statistics.logic.usecases.chart_next import ChartNext
from server.apps.statistics.logic.usecases.digest_next import DigestNext


def inject(container: punq.Container) -> None:
    """Registers the use cases that chart and sum up a tournament waiting."""
    charting = ChartNext(
        StoredCharts(),
        HistoryCharts(StoredTournaments()),
        SolverChips(settings.STATISTICS_CHART_THREADS),
    )
    container.register(ChartNext, instance=charting)
    summing = DigestNext(
        StoredDigests(),
        HistoryDigests(StoredTournaments(), StoredSolutions()),
    )
    container.register(DigestNext, instance=summing)
