"""Use case that shows where Hero loses chip EV at push/fold."""

from decimal import Decimal
from typing import Final, final

import attrs

from server.apps.statistics.logic.charts import Charts
from server.apps.statistics.logic.leaks import Leaks, Row, Sift, Worst

BREAKDOWNS: Final = ('stage', 'buyin', 'players', 'position', 'stack', 'kind')
SITUATION: Final = ('players', 'position', 'leader', 'kind', 'versus')
_LISTED: Final = 40

type Breakdowns = tuple[tuple[str, tuple[Row, ...]], ...]


@final
@attrs.define(slots=True, frozen=True)
class Report:
    """Hero's push/fold in total, by group and by situation, and the queue."""

    total: tuple[Row, ...]
    breakdowns: Breakdowns
    situations: tuple[Row, ...]
    waiting: int
    buyins: tuple[Decimal, ...]


@final
@attrs.define(slots=True, frozen=True)
class ShowLeaks:
    """Sums up the spots of a sift: Hero next to the opponents and chip EV."""

    _charts: Charts

    def __call__(self, sift: Sift) -> Report:
        """Returns the report of the spots the sift keeps."""
        charts = self._charts
        situations = Leaks(charts.counts(sift, SITUATION)).rows()[:_LISTED]
        return Report(
            total=Leaks(charts.counts(sift, ())).rows(),
            breakdowns=tuple(
                (name, Leaks(charts.counts(sift, (name,))).rows())
                for name in BREAKDOWNS
            ),
            situations=Worst(charts.worst(sift)).attached(situations),
            waiting=charts.waiting(),
            buyins=charts.buyins(),
        )
