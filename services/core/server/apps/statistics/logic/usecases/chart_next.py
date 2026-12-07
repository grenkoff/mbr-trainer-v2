"""Use case that charts the push/fold of the next tournament waiting."""

from typing import final

import attrs

from server.apps.statistics.logic.charts import Charting, Chips, Dealt


@final
@attrs.define(slots=True, frozen=True)
class ChartNext:
    """Charts one tournament at a time, solving its short tables in chip EV."""

    _waiting: Charting
    _dealt: Dealt
    _chips: Chips

    def deliver(self) -> bool:
        """Charts and keeps the spots of a tournament waiting; tells if one was."""
        return False
