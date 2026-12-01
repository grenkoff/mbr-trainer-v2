"""Ratings and totals of Hero's answers, as the trainer page shows them."""

from typing import final

import attrs

from server.apps.trainer.logic.answers import Board
from server.apps.trainer.logic.rating import Standing
from server.apps.trainer.logic.usecases.show_journal import Diary
from server.apps.trainer.views.journal import Notes


@final
@attrs.define(slots=True, frozen=True)
class Marked:
    """Rating rounded as the page shows it, with ? while it is provisional."""

    _standing: Standing

    def text(self) -> str:
        """Returns the rating rounded, with ? while provisional."""
        mark = '?' if self._standing.provisional() else ''
        return f'{round(self._standing.rating)}{mark}'


@final
@attrs.define(slots=True, frozen=True)
class Scores:
    """Board of the answers as the page shows it."""

    _board: Board
    _diary: Diary

    def facts(self) -> dict[str, object]:
        """Returns the ratings, the totals and the record of the answers, by name."""
        return {
            'ratings': self._ratings(),
            'totals': self._totals(),
            **Notes(self._diary).facts(),
        }

    def _ratings(self) -> list[tuple[int, str, int]]:
        """Returns every table size with its rating and the number of answers."""
        return [
            (players, Marked(standing).text(), standing.games)
            for players, standing in self._board.standings
        ]

    def _totals(self) -> str:
        """Returns how many answers there are, the share right and the loss."""
        board = self._board
        if not board.answers:
            return ''
        right = format(board.right / board.answers, '.0%')
        loss = format(board.loss, '.2f')
        return f'Ответов: {board.answers} · верно: {right} · потеря: {loss} BI'
