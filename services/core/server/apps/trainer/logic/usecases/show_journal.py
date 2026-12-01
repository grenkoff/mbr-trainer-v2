"""Use cases that show the record of Hero's answers and clear it."""

import datetime as dt
from typing import final

import attrs

from server.apps.trainer.logic.answers import Clock
from server.apps.trainer.logic.journal import Answered, Rated


@final
@attrs.define(slots=True, frozen=True)
class Diary:
    """Every answer with the rating after it, and the day it is read on."""

    rated: tuple[Rated, ...]
    day: dt.date


@final
@attrs.define(slots=True, frozen=True)
class ShowJournal:
    """Shows the record of every answer of Hero."""

    _answered: Answered
    _clock: Clock

    def __call__(self) -> Diary:
        """Returns the record of the answers as of today."""
        return Diary(self._answered.rated(), self._clock.now().date())


@final
@attrs.define(slots=True, frozen=True)
class ClearAnswers:
    """Deletes every answer of Hero, so the ratings start again."""

    _answered: Answered

    def __call__(self) -> None:
        """Deletes every answer."""
        self._answered.clear()
