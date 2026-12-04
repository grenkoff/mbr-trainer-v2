"""A spot and its verdict as the trainer page shows them."""

from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.deals import Judged
from server.apps.trainer.logic.hands import Hand
from server.apps.trainer.logic.spots import CALL, OPEN, OVERCALL, POSITIONS, Spot
from server.apps.trainer.logic.verdict import CLOSE, PLAY, RIGHT, Verdict
from server.apps.trainer.views.board import Marked
from server.apps.trainer.views.felt import Felt

_FOLDED: Final = 'фолд'
_PLAYS: Final = MappingProxyType({OPEN: 'Пуш', CALL: 'Колл', OVERCALL: 'Оверколл'})
_MANY: Final = 5


@final
@attrs.define(slots=True, frozen=True)
class Shown:
    """Spot as the page shows it with the felt, the blinds and the question."""

    _spot: Spot

    def facts(self) -> dict[str, object]:
        """Returns what the page shows of the spot, by name."""
        table = self._spot.table
        return {
            'blinds': f'{table.small_blind}/{table.big_blind}, анте {table.ante}',
            'felt': Felt(self._spot).facts(),
            'play': _PLAYS[self._spot.seat.kind],
            'question': self._question(),
        }

    def _question(self) -> str:
        """Returns the question Hero answers."""
        if self._spot.seat.kind == OPEN:
            return 'Все сбросили до вас. Пуш или фолд?'
        names = POSITIONS[-len(self._spot.table.stacks) :]
        shover = names[self._spot.shover[0]]
        if self._spot.seat.kind == OVERCALL:
            caller = names[self._spot.shover[1]]
            return f'{shover} идёт all-in, {caller} коллирует. Оверколл или фолд?'
        return f'{shover} идёт all-in. Колл или фолд?'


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
        rating = Marked(judged.standing).text()
        return f'Рейтинг, {players} {word}: {rating} ({change})'
