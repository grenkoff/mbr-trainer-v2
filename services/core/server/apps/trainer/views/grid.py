"""The solver's range on the grid of hands, as the trainer page shows it."""

from collections.abc import Callable
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.hands import CLASSES, Hand
from server.apps.trainer.logic.spots import CALL, OPEN, OVERCALL, POSITIONS, Spot

type Cell = tuple[str, str, str, bool]
type Shade = Callable[[int], tuple[str, str]]

_SIDE: Final = 13
_PLAYS: Final = (
    'bg-play/0',
    'bg-play/10',
    'bg-play/20',
    'bg-play/30',
    'bg-play/40',
    'bg-play/50',
    'bg-play/60',
    'bg-play/70',
    'bg-play/80',
    'bg-play/90',
    'bg-play',
)
_GAINS: Final = ('bg-play/20', 'bg-play/40', 'bg-play/60', 'bg-play/80', 'bg-play')
_LOSSES: Final = ('bg-fold/20', 'bg-fold/40', 'bg-fold/60', 'bg-fold/80', 'bg-fold')
_STEP: Final = 0.06
_TOP: Final = len(_GAINS) - 1
_TENTHS: Final = 10
_WORDS: Final = MappingProxyType({OPEN: 'пуш', CALL: 'колл', OVERCALL: 'оверколл'})


@final
@attrs.define(slots=True, frozen=True)
class Range:
    """Name of a range and its grids by how often and by how much a hand plays."""

    name: str
    plays: list[list[Cell]]
    gains: list[list[Cell]]


@final
@attrs.define(slots=True, frozen=True)
class Grid:
    """Solver's range of a spot by play and by value, with its title."""

    _spot: Spot

    def facts(self) -> Range:
        """Returns the title and both grids: by how often and by how much it plays."""
        return Range(
            name=self._title(),
            plays=self._grid(self._played),
            gains=self._grid(self._valued),
        )

    def _title(self) -> str:
        """Returns the decision and the share of the combos played."""
        names = POSITIONS[-len(self._spot.table.stacks) :]
        hero = names[self._spot.seat.index]
        share = format(self._spot.decision.share(), '.1%')
        if self._spot.seat.kind == OPEN:
            return f'Диапазон пуша {hero} — {share}'
        shover = names[self._spot.shover[0]]
        if self._spot.seat.kind == OVERCALL:
            caller = names[self._spot.shover[1]]
            return f'Оверколл {hero} против пуша {shover} и колла {caller} — {share}'
        return f'Колл {hero} против пуша {shover} — {share}'

    def _grid(self, shade: Shade) -> list[list[Cell]]:
        """Returns the rows of the grid, every hand shaded and noted."""
        cells = [self._cell(index, shade) for index in range(CLASSES)]
        starts = range(0, CLASSES, _SIDE)
        return [cells[start : start + _SIDE] for start in starts]

    def _cell(self, index: int, shade: Shade) -> Cell:
        """Returns a hand: label, colour, note and whether Hero holds it."""
        colour, note = shade(index)
        return (Hand(index).label(), colour, note, index == self._spot.hand)

    def _played(self, index: int) -> tuple[str, str]:
        """Returns the colour and the note of how often the solver plays a hand."""
        play = self._spot.decision.plays[index]
        word = _WORDS[self._spot.seat.kind]
        label = Hand(index).label()
        share = format(play, '.0%')
        colour = _PLAYS[round(play * _TENTHS)]
        return colour, f'{label}: {word} {share}'

    def _valued(self, index: int) -> tuple[str, str]:
        """Returns the colour and the note of how much playing gains over folding."""
        gap = self._spot.decision.gaps()[index]
        level = min(int(abs(gap) / _STEP), _TOP)
        colours = _GAINS if gap >= 0 else _LOSSES
        label = Hand(index).label()
        gain = format(gap, '+.3f')
        return colours[level], f'{label}: {gain} BI'
