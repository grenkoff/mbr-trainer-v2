"""Decisions against HRC summed up and worded for the page of mistakes."""

from typing import final

import attrs

from server.apps.statistics.logic.verdicts import Verdicts


@final
@attrs.define(slots=True, frozen=True)
class Summary:
    """Sums of the decisions as the page shows them."""

    _verdicts: Verdicts

    def facts(self) -> dict[str, object]:
        """Returns the row of every decision and the rows by position and stack."""
        return {}
