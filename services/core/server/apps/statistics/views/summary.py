"""Decisions against HRC summed up and worded for the page of mistakes."""

from itertools import starmap
from typing import Final, final

import attrs

from server.apps.statistics.logic.verdicts import Tally, Verdicts

_OVERALL: Final = 'Все'
_MILLI: Final = 1000
_SHARE: Final = '.0%'


@final
@attrs.define(slots=True, frozen=True)
class Summary:
    """Sums of the decisions as the page shows them."""

    _verdicts: Verdicts

    def facts(self) -> dict[str, object]:
        """Returns the row of every decision and the rows by position and stack."""
        verdicts = self._verdicts
        total = verdicts.total()
        if not total.decisions:
            return {}
        return {
            'overall': self._row(_OVERALL, total),
            'positions': list(starmap(self._row, verdicts.positions())),
            'stacks': list(starmap(self._row, verdicts.stacks())),
        }

    def _row(self, label: str, tally: Tally) -> list[str]:
        """Returns a row with the label, decisions, mistakes, losses and plays."""
        count = tally.decisions
        each = tally.loss / count * _MILLI
        return [
            label,
            str(count),
            format(tally.mistakes / count, _SHARE),
            format(tally.loss, '.2f'),
            format(each, '.1f'),
            format(tally.plays / count, _SHARE),
            format(tally.best_plays / count, _SHARE),
        ]
