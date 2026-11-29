"""Contents of uploaded texts: hands, summaries and set-ups."""

import contextlib
import re
from typing import Final, final

import attrs

from server.apps.histories.logic.batch import KeptHand
from server.apps.histories.logic.final_table import FinalTable, UnfitHandError
from server.apps.histories.logic.hand_text import HandText, UnreadableHandError
from server.apps.histories.logic.summary_text import (
    SummaryText,
    UnreadableSummaryError,
)
from server.apps.histories.public.setups import Setup
from server.apps.histories.public.tournaments import Summary

_BETWEEN_HANDS: Final = re.compile(r'\n\s*\n(?=Poker Hand #)')


@final
@attrs.define(slots=True, frozen=True)
class HistoryText:
    """Text of a hand history file: hands one after another."""

    _text: str

    def hands(self) -> tuple[KeptHand, ...]:
        """Returns the readable hands with their texts."""
        blocks = (block.strip() for block in _BETWEEN_HANDS.split(self._text))
        found = []
        for block in blocks:
            with contextlib.suppress(UnreadableHandError):
                found.append(KeptHand(hand=HandText(block).hand(), raw=block))
        return tuple(found)


@final
@attrs.define(slots=True, frozen=True)
class SummaryTexts:
    """Texts that may be tournament summaries."""

    _texts: tuple[str, ...]

    def summaries(self) -> tuple[Summary, ...]:
        """Returns the summaries of the texts that are summaries."""
        found = []
        for text in self._texts:
            with contextlib.suppress(UnreadableSummaryError):
                found.append(SummaryText(text).summary())
        return tuple(found)


@final
@attrs.define(slots=True, frozen=True)
class FinalTables:
    """Hands that may give set-ups of push/fold."""

    _hands: tuple[KeptHand, ...]

    def setups(self) -> tuple[Setup, ...]:
        """Returns the set-ups of the hands that fit push/fold."""
        found = []
        for kept in self._hands:
            with contextlib.suppress(UnfitHandError):
                found.append(FinalTable(kept.hand).setup())
        return tuple(found)
