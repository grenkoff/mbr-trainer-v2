"""Hero's decisions against HRC worded for the pages of mistakes."""

from typing import Final, final

import attrs

from server.apps.statistics.logic.classes import Cell
from server.apps.statistics.logic.decisions import PLAY, Scored
from server.apps.statistics.logic.mistakes import Sheet

_SIDE: Final = 13
_SHADES: Final = ('bg-play/0', 'bg-play/25', 'bg-play/50', 'bg-play/75', 'bg-play')
_QUARTERS: Final = 4
_KINDS: Final = {'open': 'пуш', 'call': 'колл пуша'}
_FOLDED: Final = 'фолд'


@final
@attrs.define(slots=True, frozen=True)
class Errors:
    """Page of decisions worded for the list."""

    _sheet: Sheet

    def facts(self) -> dict[str, object]:
        """Returns the rows, the page, the pages and the number of decisions, by name."""
        sheet = self._sheet
        return {
            'rows': [Shown(scored).row() for scored in sheet.rows],
            'page': sheet.page,
            'pages': sheet.pages,
            'total': sheet.total,
            'previous': sheet.page - 1,
            'next': sheet.page + 1 if sheet.page < sheet.pages else 0,
        }


@final
@attrs.define(slots=True, frozen=True)
class Shown:
    """Decision of Hero worded for a row of the list or for its own page."""

    _scored: Scored

    def row(self) -> tuple[str, ...]:
        """Returns the hand, when, the table, the decision, the cards and the loss."""
        scored = self._scored
        return (
            scored.hand,
            scored.played_at.strftime('%d.%m.%Y %H:%M'),
            str(scored.players),
            scored.position,
            _KINDS[scored.kind],
            format(scored.depth, '.1f'),
            ' '.join(scored.cards),
            self._word(scored.answer),
            self._word(scored.best()),
            format(scored.loss(), '.3f'),
        )

    def facts(self) -> dict[str, object]:
        """Returns what the page of the decision shows, by name."""
        scored = self._scored
        return {
            'row': self.row(),
            'gain': format(scored.gain(), '.3f'),
            'fold': format(scored.choice.fold, '.3f'),
            'share': format(scored.share(), '.1%'),
            'label': scored.label(),
            'grid': self._grid(),
        }

    def _word(self, answer: str) -> str:
        """Returns the name of an answer: the decision itself, or a fold."""
        return _KINDS[self._scored.kind] if answer == PLAY else _FOLDED

    def _grid(self) -> list[list[tuple[str, str, bool]]]:
        """Returns the rows of the grid: every class, its shade and Hero's mark."""
        plays = self._scored.choice.plays
        cells = [
            (Cell(index).label(), _SHADES[round(play * _QUARTERS)], index == self._scored.cell())
            for index, play in enumerate(plays)
        ]
        return [cells[start : start + _SIDE] for start in range(0, len(cells), _SIDE)]
