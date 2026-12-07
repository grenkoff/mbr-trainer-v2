"""Report of the leaks worded for its page: labels, shares and bb."""

from collections.abc import Sequence
from decimal import Decimal
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.statistics.logic.charting import Spot
from server.apps.statistics.logic.leaks import Row, Tally
from server.apps.statistics.logic.usecases.show_leaks import Report

_KINDS: Final = MappingProxyType({
    'open': 'Пуш',
    'call': 'Колл пуша',
    'overcall': 'Оверколл',
})
_STAGES: Final = MappingProxyType({'True': 'Финальный стол', 'False': 'Rush'})
_TITLES: Final = MappingProxyType({
    'stage': 'Стадия',
    'buyin': 'Бай-ин',
    'players': 'Игроков',
    'position': 'Позиция',
    'stack': 'Стек',
    'kind': 'Решение',
})
_ANSWERS: Final = MappingProxyType({'play': 'играть', 'fold': 'фолд', 'other': 'лимп'})
_SHARE: Final = '.0%'
_BB: Final = '.2f'
_EACH: Final = '.3f'
_NONE: Final = '—'


@final
@attrs.define(slots=True, frozen=True)
class Worded:
    """Report of the leaks as its page shows it."""

    _report: Report

    def facts(self) -> dict[str, object]:
        """Returns the queue, the total, the breakdowns and the situations."""
        report = self._report
        facts: dict[str, object] = {'waiting': report.waiting}
        if not report.total:
            return facts
        return {
            **facts,
            'total': _total(report.total[0].mine),
            'breakdowns': [
                (_TITLES[name], [_group(name, row) for row in rows])
                for name, rows in report.breakdowns
            ],
            'situations': [_situation(row) for row in report.situations],
        }


def _total(mine: Tally) -> dict[str, str]:
    """Returns Hero's decisions, mistakes and losses in total."""
    return {
        'decisions': str(mine.decisions),
        'mistakes': str(mine.mistakes),
        'loss': format(mine.loss(), _BB),
        'tight': format(mine.tight, _BB),
        'loose': format(mine.loose, _BB),
        'each': format(mine.each(), _EACH),
    }


def _group(name: str, row: Row) -> list[str]:
    """Returns a row of a breakdown: its label, Hero, the equilibrium, opponents."""
    mine = row.mine
    return [
        _label(name, row.key[0]),
        str(mine.decisions),
        format(mine.played(), _SHARE),
        format(mine.equilibrium(), _SHARE),
        _share(row.theirs, row.theirs.played()),
        str(mine.mistakes),
        format(mine.loss(), _BB),
        format(mine.each(), _EACH),
    ]


def _situation(row: Row) -> dict[str, object]:
    """Returns a situation with Hero's play, the opponents' and the costly hands."""
    *seats, kind, versus = row.key
    mine = row.mine
    theirs = row.theirs
    return {
        'cells': [
            *seats,
            _KINDS[kind],
            versus or _NONE,
            str(mine.decisions),
            format(mine.played(), _SHARE),
            format(mine.equilibrium(), _SHARE),
            str(theirs.decisions),
            _share(theirs, theirs.played()),
            _share(theirs, theirs.equilibrium()),
            str(mine.mistakes),
            format(mine.tight, _BB),
            format(mine.loose, _BB),
            format(mine.loss(), _BB),
        ],
        'worst': _hands(row.worst),
    }


def _hands(spots: Sequence[Spot]) -> list[list[str]]:
    """Returns Hero's costly hands: number, cards, stack, answer, best, loss."""
    return [
        [
            spot.hand,
            spot.cards,
            format(spot.depth, '.1f'),
            ' → '.join((_ANSWERS[spot.answer], _ANSWERS[spot.best])),
            format(spot.loss, _BB),
        ]
        for spot in spots
    ]


def _label(name: str, key: str) -> str:
    """Returns the label of a group of a breakdown."""
    match name:
        case 'stage':
            return _STAGES[key]
        case 'buyin':
            amount = format(Decimal(key).normalize(), 'f')
            return f'${amount}'
        case 'kind':
            return _KINDS[key]
        case _:
            return key


def _share(tally: Tally, share: float) -> str:
    """Returns a share of the decisions of a tally, or a dash without any."""
    return format(share, _SHARE) if tally.decisions else _NONE
