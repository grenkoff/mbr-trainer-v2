"""Statistics as the page shows them."""

from collections import Counter
from collections.abc import Sequence
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.statistics.logic.stages import Stage
from server.apps.statistics.logic.tournaments import Stats

type Line = tuple[str, ...]
type Table = tuple[str, list[Line], list[Line]]

_SHARES: Final = (
    ('vpip', 'hands'),
    ('pfr', 'hands'),
    ('rfi', 'rfi_opp'),
    ('open_shove', 'rfi_opp'),
    ('limp', 'rfi_opp'),
    ('threebet', 'threebet_opp'),
    ('vs_shove_call', 'vs_shove_opp'),
)
NONE: Final = '—'
_CHIPS: Final = '+,.0f'
_MONEY: Final = '+.2f'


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
            'stages': staged(self._stats.stages),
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
            *self._swings(),
        ]

    def _swings(self) -> list[tuple[str, str]]:
        """Returns the Rush chips and the final-table money, adjusted for all-ins."""
        swings = self._stats.swings
        return [
            ('Фишки Rush', format(swings.rush, _CHIPS)),
            ('Фишки Rush, олл-ин EV', format(swings.rush_ev, _CHIPS)),
            ('Деньги ФТ, BI', format(swings.final, _MONEY)),
            ('Деньги ФТ, олл-ин EV', format(swings.final_ev, _MONEY)),
            ('EV в раздачах Hero', format(swings.final_mine, _MONEY)),
            ('EV в чужих раздачах', format(swings.final_others, _MONEY)),
        ]

    def _roi(self) -> str:
        """Returns the mean return with its standard error, or a dash."""
        roi = self._stats.totals.roi
        if not roi:
            return NONE
        mean, error = roi
        shown = format(mean, '+.1%')
        spread = format(error, '.1%')
        return f'{shown} ± {spread}'


def staged(stages: Sequence[Stage]) -> list[Table]:
    """Returns the preflop tables of every stage: by position and by stack."""
    return [
        (
            stage.name,
            [_line('Все', stage.total), *starmap(_line, stage.positions)],
            list(starmap(_line, stage.stacks)),
        )
        for stage in stages
    ]


def _line(name: str, counts: Counter[str]) -> Line:
    """Returns a row of a preflop table: its name, hands and every share."""
    shares = (share(counts, part, whole) for part, whole in _SHARES)
    return (name, str(counts['hands']), *shares)


def share(counts: Counter[str], part: str, whole: str) -> str:
    """Returns the share of a count in percent, or a dash without a chance."""
    if not counts[whole]:
        return NONE
    return format(counts[part] / counts[whole], '.0%')
