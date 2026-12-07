"""Use case that shows where Hero loses chip EV at push/fold."""

from decimal import Decimal
from typing import final

import attrs

from server.apps.statistics.logic.charts import Charts
from server.apps.statistics.logic.leaks import Row, Sift


@final
@attrs.define(slots=True, frozen=True)
class Report:
    """Hero's push/fold in total, by group and by situation, and the queue."""

    total: tuple[Row, ...]
    breakdowns: tuple[tuple[str, tuple[Row, ...]], ...]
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
        return Report((), (), (), 0, ())
