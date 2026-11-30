"""A spot and its verdict as the trainer page shows them."""

from itertools import starmap
from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.deals import Judged
from server.apps.trainer.logic.hands import Hand
from server.apps.trainer.logic.spots import CALL, OPEN, POSITIONS, Spot
from server.apps.trainer.logic.verdict import CLOSE, PLAY, RIGHT, Verdict

_ALL_IN: Final = 'all-in'
_FOLDED: Final = 'фолд'
_PLAYS: Final = MappingProxyType({OPEN: 'Пуш', CALL: 'Колл'})
_MANY: Final = 5


@final
@attrs.define(slots=True, frozen=True)
class Shown:
    """Spot as the page shows it: seats, blinds, cards, question."""

    _spot: Spot

    def facts(self) -> dict[str, object]:
        """Returns what the page shows of the spot, by name."""
        table = self._spot.table
        return {
            'seats': self._seats(),
            'blinds': f'{table.small_blind}/{table.big_blind}, анте {table.ante}',
            'cards': self._spot.cards,
            'play': _PLAYS[self._spot.seat.kind],
            'question': self._question(),
        }

    def _seats(self) -> list[tuple[str, float, bool, str]]:
        """Returns every seat: position, stack in bb, Hero or not, action."""
        return list(starmap(self._seat, enumerate(self._names())))

    def _seat(self, index: int, name: str) -> tuple[str, float, bool, str]:
        """Returns a seat: position, stack in bb, Hero or not, what he did before."""
        table = self._spot.table
        depth = table.stacks[index] / table.big_blind
        hero = self._spot.seat.index
        folded = _FOLDED if index < hero else ''
        action = _ALL_IN if index in self._spot.shover else folded
        return (name, depth, index == hero, action)

    def _question(self) -> str:
        """Returns the question Hero answers."""
        if self._spot.seat.kind == OPEN:
            return 'Все сбросили до вас. Пуш или фолд?'
        shover = self._names()[self._spot.shover[0]]
        return f'{shover} идёт all-in. Колл или фолд?'

    def _names(self) -> tuple[str, ...]:
        """Returns the positions of the table in preflop order."""
        return POSITIONS[-len(self._spot.table.stacks) :]


@final
@attrs.define(slots=True, frozen=True)
class Judgement:
    """Verdict on an answer as the page words it."""

    _spot: Spot
    _verdict: Verdict

    def words(self) -> dict[str, str]:
        """Returns the title and the detail of the verdict and both values."""
        verdict = self._verdict
        gap = verdict.play - verdict.fold
        cost = f'{verdict.cost:.3f} BI'
        return {
            'title': self._title(),
            'detail': self._detail(cost),
            'play': f'{verdict.play:.3f}',
            'fold': f'{verdict.fold:.3f}',
            'gap': format(gap, '+.3f'),
            'share': f'{verdict.share:.0%}',
        }

    def _title(self) -> str:
        """Returns the title: right, close, or the mistake with the best choice."""
        titles = {RIGHT: 'Верно', CLOSE: 'Почти без разницы'}
        return titles.get(self._verdict.outcome, f'Ошибка — лучше {self._best()}')

    def _detail(self, cost: str) -> str:
        """Returns the best choice of the hand, or what the answer cost."""
        hand = Hand(self._spot.hand).label()
        best = f'{hand}: {self._best()}'
        details = {RIGHT: best, CLOSE: f'Разница {cost}'}
        return details.get(self._verdict.outcome, f'Потеря {cost}')

    def _best(self) -> str:
        """Returns the best choice in words."""
        if self._verdict.best == PLAY:
            return _PLAYS[self._spot.seat.kind].lower()
        return _FOLDED


@final
@attrs.define(slots=True, frozen=True)
class Rated:
    """Rating after an answer as the page words it."""

    _judged: Judged

    def line(self) -> str:
        """Returns the rating of the table size and its change."""
        judged = self._judged
        players = len(judged.spot.table.stacks)
        word = 'игрока' if players < _MANY else 'игроков'
        change = format(judged.change, '+.1f')
        return f'Рейтинг, {players} {word}: {self._rating()} ({change})'

    def _rating(self) -> str:
        """Returns the rating, with ? while it is provisional."""
        standing = self._judged.standing
        mark = '?' if standing.provisional() else ''
        return f'{round(standing.rating)}{mark}'
