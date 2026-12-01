"""Statistics as the page shows them."""

from collections import Counter
from collections.abc import Sequence
from itertools import starmap
from typing import Final, final

import attrs

from server.apps.statistics.logic.stages import Stage
from server.apps.statistics.logic.tournaments import Stats
from server.apps.statistics.views.chart import Chart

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
_KNOCKOUTS: Final = '.1f'
_MONEY_CURVES: Final = (
    'Фактически',
    'Средние баунти',
    '+ олл-ины ФТ по EV',
    'Без удачи',
)
_RUSH_CURVES: Final = ('Фактически', 'chipEV')


@final
@attrs.define(slots=True, frozen=True)
class Report:
    """Stats of the tournaments filtered, worded for the page."""

    _stats: Stats

    def facts(self) -> dict[str, object]:
        """Returns the tiles, the charts, the places and the preflop tables, by name."""
        curves = self._stats.curves
        return {
            'tiles': self._tiles(),
            'money': Chart(_MONEY_CURVES, curves.money, _MONEY).facts(),
            'rush': Chart(_RUSH_CURVES, curves.rush, _CHIPS).facts(),
            'luck': self._luck(),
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
            ('ROI', _spread(totals.roi)),
            ('Баунти, BI', format(totals.bounties, '.2f')),
        ]

    def _luck(self) -> list[tuple[str, str]]:
        """Returns the returns without luck and the swings of chips, money, bounties."""
        stats = self._stats
        returns = stats.returns
        swings = stats.swings
        finals = stats.finals
        return [
            ('ROI со средними баунти', _spread(returns.mean)),
            ('ROI с олл-инами ФТ по EV', _spread(returns.expected)),
            ('ROI без удачи', _spread(returns.luckless)),
            (
                'Фишки Rush: факт / олл-ин EV',
                _pair(swings.rush, swings.rush_ev, _CHIPS),
            ),
            (
                'Деньги ФТ, BI: факт / олл-ин EV',
                _pair(swings.final, swings.final_ev, _MONEY),
            ),
            (
                'EV олл-инов ФТ: свои / чужие',
                _pair(swings.final_mine, swings.final_others, _MONEY),
            ),
            ('Стоимость на входе в ФТ, BI', format(finals.start, '.3f')),
            (
                'Удача в олл-инах ФТ: свои / чужие',
                _pair(finals.luck_mine, finals.luck_others, _MONEY),
            ),
            (
                'Нокаутов: ФТ / конец Rush',
                _pair(swings.knockouts, swings.knockouts_rush, _KNOCKOUTS),
            ),
            ('Баунти на нокаут, BI', self._per_knockout()),
        ]

    def _per_knockout(self) -> str:
        """Returns the bounties received per knockout, or a dash without any."""
        swings = self._stats.swings
        knockouts = swings.knockouts + swings.knockouts_rush
        if not knockouts:
            return NONE
        return format(self._stats.totals.bounties / knockouts, '.3f')


def _spread(spread: Sequence[float]) -> str:
    """Returns a mean return with its standard error, or a dash without one."""
    if not spread:
        return NONE
    mean, error = spread
    return f'{format(mean, "+.1%")} ± {format(error, ".1%")}'


def _pair(first: float, second: float, shape: str) -> str:
    """Returns two numbers in one shape, the first one first."""
    return f'{format(first, shape)} / {format(second, shape)}'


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
