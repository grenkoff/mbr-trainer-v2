"""Statistics as the page shows them."""

from collections import Counter
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.statistics.logic.tournaments import Stats

type Line = tuple[str, ...]

_SHARES: Final = (
    ('vpip', 'hands'),
    ('pfr', 'hands'),
    ('rfi', 'rfi_opp'),
    ('open_shove', 'rfi_opp'),
    ('limp', 'rfi_opp'),
    ('threebet', 'threebet_opp'),
    ('vs_shove_call', 'vs_shove_opp'),
)
_NONE: Final = '—'


@final
@attrs.define(slots=True, frozen=True)
class Report:
    """Stats of the tournaments filtered, worded for the page."""

    _stats: Stats

    def facts(self) -> dict[str, object]:
        """Returns the tiles, the places and the preflop tables, by name."""
        return {
            'tiles': self._tiles(),
            'places': self._stats.totals.places,
            'stages': [
                (
                    stage.name,
                    [
                        _line('Все', stage.total),
                        *starmap(_line, stage.positions),
                    ],
                    list(starmap(_line, stage.stacks)),
                )
                for stage in self._stats.stages
            ],
        }

    def _tiles(self) -> list[tuple[str, str]]:
        """Returns the totals of the tournaments, each with its label."""
        totals = self._stats.totals
        return [
            ('Турниров', str(totals.tournaments)),
            ('Финальных столов', str(totals.final_tables)),
            ('В деньгах, 1-3', str(totals.paid)),
            ('ROI', self._roi()),
            ('Баунти, BI', format(totals.bounties, '.2f')),
        ]

    def _roi(self) -> str:
        """Returns the mean return with its standard error, or a dash."""
        roi = self._stats.totals.roi
        if not roi:
            return _NONE
        mean, error = roi
        shown = format(mean, '+.1%')
        spread = format(error, '.1%')
        return f'{shown} ± {spread}'


def _line(name: str, counts: Counter[str]) -> Line:
    """Returns a row of a preflop table: its name, hands and every share."""
    shares = (_share(counts, part, whole) for part, whole in _SHARES)
    return (name, str(counts['hands']), *shares)


def _share(counts: Counter[str], part: str, whole: str) -> str:
    """Returns the share of a count in percent, or a dash without a chance."""
    if not counts[whole]:
        return _NONE
    return format(counts[part] / counts[whole], '.0%')
