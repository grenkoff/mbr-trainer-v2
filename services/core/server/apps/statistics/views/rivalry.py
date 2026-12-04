"""The average opponent worded for its page."""

from collections import Counter
from collections.abc import Sequence
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.statistics.logic.rivals import Line, Tally
from server.apps.statistics.logic.showing import Sight
from server.apps.statistics.logic.stages import Stage
from server.apps.statistics.logic.tournaments import Opponents
from server.apps.statistics.views.heat import Heat
from server.apps.statistics.views.report import NONE, share, staged

_TILES: Final = (
    ('VPIP', 'vpip', 'hands'),
    ('PFR', 'pfr', 'hands'),
    ('Первым в банк', 'rfi', 'rfi_opp'),
    ('Опен-пуш', 'open_shove', 'rfi_opp'),
    ('3-бет', 'threebet', 'threebet_opp'),
    ('Колл пуша', 'vs_shove_call', 'vs_shove_opp'),
)
_KINDS: Final = MappingProxyType({
    'open': 'Пуш',
    'call': 'Колл пуша',
    'overcall': 'Оверколл',
})
_MILLI: Final = 1000
_PERCENT: Final = '.0%'


@final
@attrs.define(slots=True, frozen=True)
class Rivalry:
    """Opponents of the tournaments filtered, worded for the page."""

    _opponents: Opponents
    _sight: Sight

    def facts(self) -> dict[str, object]:
        """Returns the tiles, preflop, decisions and hands shown, by name."""
        opponents = self._opponents
        counts = opponents.showing.counts(self._sight)
        return {
            'tiles': self._tiles(),
            'stages': staged(opponents.theirs),
            'positions': list(map(_row, opponents.rivals.positions())),
            'depths': list(map(_row, opponents.rivals.depths())),
            'grid': Heat(counts).rows(),
            'shown': sum(counts),
        }

    def _tiles(self) -> list[tuple[str, str, str]]:
        """Returns the shares of the opponents and of Hero, each with its label."""
        theirs = _summed(self._opponents.theirs)
        mine = _summed(self._opponents.mine)
        return [
            (label, share(theirs, part, whole), share(mine, part, whole))
            for label, part, whole in _TILES
        ]


def _summed(stages: Sequence[Stage]) -> Counter[str]:
    """Returns the counts of every stage added up."""
    return sum((stage.total for stage in stages), Counter())


def _row(line: Line) -> list[str]:
    """Returns a row of the decisions: kind, label, how many, shares and shown."""
    tally = line.tally
    return [
        _KINDS[line.kind],
        line.label,
        str(tally.decisions),
        format(tally.played, _PERCENT),
        format(tally.hrc, _PERCENT),
        format(tally.played - tally.hrc, '+.0%'),
        format(tally.other, _PERCENT),
        *_shown(tally),
    ]


def _shown(tally: Tally) -> tuple[str, ...]:
    """Returns the hands shown, how many of them HRC folds and the loss in mBI."""
    if not tally.shown:
        return (NONE, NONE, NONE)
    return (
        str(tally.shown),
        format(tally.folds, _PERCENT),
        format(tally.loss * _MILLI, '.1f'),
    )
