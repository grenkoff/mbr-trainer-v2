"""Answers of the old trainer, one JSON record a line."""

import datetime as dt
from typing import Final, final

import attrs
import msgspec

from server.apps.trainer.logic.answers import Record

_MILLISECONDS: Final = 1000


@final
class _Line(msgspec.Struct, frozen=True):
    """One answer as the old trainer kept it, its keys in the order of the export."""

    cost: float
    correct: bool
    difficulty: str
    gap: float
    hand: str
    kind: str
    model: str
    players: int
    position: str
    ts: int


@final
@attrs.define(slots=True, frozen=True)
class ExportedAnswers:
    """Adapter: answers exported from the table of the old trainer as JSON lines."""

    _text: str

    def records(self) -> tuple[Record, ...]:
        """Returns every answer of the export, or raises on a line it cannot read."""
        lines = (line for line in self._text.splitlines() if line.strip())
        return tuple(map(self._record, lines))

    def _record(self, line: str) -> Record:
        """Returns the answer of one line."""
        read = msgspec.json.decode(line, type=_Line)
        return Record(
            answered_at=dt.datetime.fromtimestamp(read.ts / _MILLISECONDS, tz=dt.UTC),
            players=read.players,
            position=read.position,
            kind=read.kind,
            difficulty=read.difficulty,
            model=read.model,
            hand=read.hand,
            correct=read.correct,
            cost=read.cost,
            gap=read.gap,
        )
