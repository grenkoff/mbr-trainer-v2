"""Record of Hero's answers as the trainer page shows it."""

import operator
from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.journal import Curve, Journal, Line, Split, Tally
from server.apps.trainer.logic.usecases.show_journal import Diary
from server.apps.trainer.views.clearing import ClearForm

type Row = tuple[str, ...]

_KINDS: Final = MappingProxyType({
    'open': 'пуш',
    'call': 'колл пуша',
    'overcall': 'оверколл',
})
_KIND_TITLES: Final = MappingProxyType({
    'open': 'Пуш',
    'call': 'Колл пуша',
    'overcall': 'Оверколл',
})
_DIFFICULTIES: Final = MappingProxyType({
    'natural': 'Как за столом',
    'easy': 'Лёгкие',
    'medium': 'Средние',
    'hard': 'Трудные',
    'mix': 'Смесь',
})
_WIDTH: Final = 100
_HEIGHT: Final = 38
_MILLI: Final = 1000
_NONE: Final = '—'
_SHIFT: Final = '+.0f'


@final
@attrs.define(slots=True, frozen=True)
class Notes:
    """Record of the answers worded for the trainer page."""

    _diary: Diary

    def facts(self) -> dict[str, object]:
        """Returns the curve, the best, today, the tallies and the latest, by name."""
        journal = Journal(self._diary.rated)
        latest = journal.latest()
        players = latest[0].record.players if latest else 0
        curve = Curve(self._diary.rated, players)
        peak = curve.peak()
        return {
            'curve': Sparkline(curve.ratings()).points(),
            'table': players,
            'peak': str(round(peak[0])) if peak else _NONE,
            'today': self._today(journal, curve),
            'tallies': _tallies(journal),
            'latest': [_line(line) for line in latest],
            'clearing': ClearForm(),
        }

    def _today(self, journal: Journal, curve: Curve) -> str:
        """Returns how many answers today, how many right and the move of the rating."""
        day = self._diary.day
        today = journal.today(day)
        answers = today.answers
        right = today.right
        change = format(curve.change(day), _SHIFT)
        return f'{answers} · верно {right} · {change}'


@final
@attrs.define(slots=True, frozen=True)
class Sparkline:
    """Ratings drawn as a line scaled to their own range."""

    _ratings: Sequence[float]

    def points(self) -> str:
        """Returns the points of the line, or nothing for fewer than two ratings."""
        if len(self._ratings) < 2:
            return ''
        pairs = zip(self._lefts(), self._tops(), strict=True)
        return ' '.join(f'{left},{top}' for left, top in pairs)

    def _lefts(self) -> list[str]:
        """Returns how far along the line every rating is."""
        count = len(self._ratings)
        step = _WIDTH / (count - 1)
        return [format(step * place, '.2f') for place in range(count)]

    def _tops(self) -> list[str]:
        """Returns how far down every rating is, the highest at the top."""
        low = min(self._ratings)
        span = max(max(self._ratings) - low, 1)
        heights = [(rating - low) / span for rating in self._ratings]
        return [format(_HEIGHT * (1 - height), '.2f') for height in heights]


def _tallies(journal: Journal) -> list[Row]:
    """Returns every tally: in all, by kind, by difficulty and by table size."""
    kinds = journal.split(operator.attrgetter('kind'))
    difficulties = journal.split(operator.attrgetter('difficulty'))
    tables = journal.split(lambda record: f'{record.players} игроков')
    return [
        _row('Все', journal.total()),
        *_titled(kinds, _KIND_TITLES),
        *_titled(difficulties, _DIFFICULTIES),
        *_titled(tables, {}),
    ]


def _titled(split: Split, titles: Mapping[str, str]) -> list[Row]:
    """Returns the rows of a split, every label under its title."""
    return [_row(titles.get(name, name), tally) for name, tally in split]


def _row(label: str, tally: Tally) -> Row:
    """Returns a row of a tally: label, answers, share right, loss and per answer."""
    if not tally.answers:
        return (label, '0', _NONE, _NONE, _NONE)
    return (
        label,
        str(tally.answers),
        format(tally.right / tally.answers, '.0%'),
        format(tally.loss, '.2f'),
        format(tally.loss / tally.answers * _MILLI, '.1f'),
    )


def _line(line: Line) -> Row:
    """Returns an answer listed: right or not, hand, where, and the move."""
    record = line.record
    kind = _KINDS.get(record.kind, record.kind)
    mark = '✔' if record.correct else '✘'
    where = f'{record.players}p {record.position}, {kind}'
    return (mark, record.hand, where, format(line.change, _SHIFT))
