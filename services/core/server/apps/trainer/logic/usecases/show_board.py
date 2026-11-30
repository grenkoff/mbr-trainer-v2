"""Use case that shows the ratings and the totals of Hero's answers."""

from typing import final

import attrs

from server.apps.trainer.logic.answers import Answers, Board


@final
@attrs.define(slots=True, frozen=True)
class ShowBoard:
    """Shows the rating of every table size and the totals of the answers."""

    _answers: Answers

    def __call__(self) -> Board:
        """Returns the board of the answers."""
        return self._answers.board()
