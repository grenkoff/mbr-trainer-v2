"""Use case that charts the push/fold of the next tournament waiting."""

from typing import final

import attrs

from server.apps.statistics.logic.charting import Charted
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
        for tournament in self._waiting.stale():
            deals = [deal for deal in self._dealt.dealt(tournament) if deal.due()]
            plans = self._chips.plans(deals)
            spots = tuple(
                spot
                for deal, plan in zip(deals, plans, strict=True)
                for spot in Charted(deal, plan).spots()
            )
            self._waiting.keep(tournament, spots)
            return True
        return False
