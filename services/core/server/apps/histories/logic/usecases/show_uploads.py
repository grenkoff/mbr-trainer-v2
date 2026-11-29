"""Use case that shows what the module holds and the latest uploads."""

from __future__ import annotations

from typing import TYPE_CHECKING, final

import attrs

if TYPE_CHECKING:
    from server.apps.histories.logic.histories import Totals
    from server.apps.histories.logic.overview import Overview


@final
@attrs.define(slots=True, frozen=True)
class ShowUploads:
    """Shows the totals of the module and a number of its latest uploads."""

    _totals: Totals
    _latest: int

    def __call__(self) -> Overview:
        """Returns the totals and the latest uploads, newest first."""
        return self._totals.overview(self._latest)
