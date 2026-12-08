"""Hero's preflop play in one hand, counted as the old statistics did."""

from collections import Counter
from collections.abc import Sequence
from typing import Final, final

import attrs

from server.apps.statistics.logic.classes import Holding

HERO: Final = 'Hero'
_RAISES: Final = frozenset(('raise', 'bet'))
_PUTS: Final = frozenset(('call', 'raise', 'bet'))
_CALL: Final = 'call'
_UNOPENED: Final = 'unopened'
_RAISE: Final = 'raise'
_SHOVE: Final = 'allin'
_LIMP: Final = 'limp'
_BIG_BLIND: Final = 'BB'


@final
@attrs.define(slots=True, frozen=True)
class Move:
    """Preflop action of a player: fold, check, call, bet or raise, all-in or not."""

    name: str
    verb: str
    all_in: bool


@final
@attrs.define(slots=True, frozen=True)
class Seen:
    """Hand as Hero sat in it: stage, position, stack in bb and the preflop moves."""

    final: bool
    position: str
    depth: float
    moves: tuple[Move, ...]
    player: str = HERO
    cards: tuple[str, ...] = ()

    def counts(self) -> Counter[str]:
        """Returns the counts of the hand: dealt, VPIP, PFR and the chances taken."""
        mine = self._mine()
        counts = Counter(
            hands=1,
            vpip=int(any(move.verb in _PUTS for move in mine)),
            pfr=int(any(move.verb in _RAISES for move in mine)),
        )
        if mine:
            before = self.moves[: self.moves.index(mine[0])]
            facing = _facing(before)
            counts.update(self._chances(facing, _answer(mine[0], facing)))
        return counts

    def showed(self) -> tuple[str, ...]:
        """Returns call or shove for a shown call of a shove or a shown open shove."""
        mine = self._mine()
        if not self.cards or not mine:
            return ()
        cut = self.moves.index(mine[0])
        facing = _facing(self.moves[:cut])
        answer = _answer(mine[0], facing)
        if facing == _SHOVE and answer in {_CALL, _SHOVE}:
            return (_CALL,)
        if facing == _UNOPENED and answer == _SHOVE:
            return ('shove',)
        return ()

    def classes(self, kind: str) -> Counter[int]:
        """Returns the class of the cards shown after a line of a kind, if they were."""
        if kind not in self.showed():
            return Counter()
        return Counter((Holding(self.cards).index(),))

    def _mine(self) -> list[Move]:
        """Returns the moves of the player."""
        return [move for move in self.moves if move.name == self.player]

    def _chances(self, facing: str, answer: str) -> dict[str, int]:
        """Returns the chance Hero faced first and whether he took it."""
        if facing == _UNOPENED and self.position != _BIG_BLIND:
            return {
                'rfi_opp': 1,
                'rfi': int(answer in {_RAISE, _SHOVE}),
                'open_shove': int(answer == _SHOVE),
                'limp': int(answer == _LIMP),
            }
        if facing == _RAISE:
            return {'threebet_opp': 1, 'threebet': int(answer in {_RAISE, _SHOVE})}
        if facing == _SHOVE:
            return {'vs_shove_opp': 1, 'vs_shove_call': int(answer in {_CALL, _SHOVE})}
        return {}


def _facing(before: Sequence[Move]) -> str:
    """Returns what Hero faces: unopened, limps, one raise, a shove, or more."""
    raises = [move for move in before if move.verb in _RAISES]
    if not raises:
        return _LIMP if any(move.verb == _CALL for move in before) else _UNOPENED
    after = before[before.index(raises[-1]) + 1 :]
    called = any(move.verb == _CALL for move in after)
    if raises[-1].all_in:
        return f'{_SHOVE}+call' if called else _SHOVE
    if len(raises) > 1 or called:
        return 'more'
    return _RAISE


def _answer(move: Move, facing: str) -> str:
    """Returns Hero's answer: a shove, a limp, or the verb itself."""
    if move.verb in _RAISES and move.all_in:
        return _SHOVE
    if move.verb == _CALL and facing == _UNOPENED:
        return _LIMP
    return move.verb
