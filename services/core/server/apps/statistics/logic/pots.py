"""Chips the players of a hand put in the pot."""

import itertools
import operator
from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Final, final

import attrs

_RAISE: Final = 'raise'
_ON_STREET: Final = frozenset(('sb', 'bb', 'call', 'bet', _RAISE))


@final
@attrs.define(slots=True, frozen=True)
class Bet:
    """Action of a player on a street: chips it adds, or the total it raises to."""

    name: str
    verb: str
    amount: int = 0
    to: int = 0
    street: str = 'PRE'

    def added(self, already: int) -> int:
        """Returns the chips the bet adds to what its player put on the street."""
        return self.to - already if self.verb == _RAISE else self.amount


@final
@attrs.define(slots=True, frozen=True)
class Pot:
    """Bets of a hand and the chips returned uncalled."""

    _bets: Sequence[Bet]
    _returned: Mapping[str, int]

    def put(self) -> Counter[str]:
        """Returns the chips every player put in, net of the chips returned."""
        streets = itertools.groupby(self._bets, key=operator.attrgetter('street'))
        put = (_street(list(bets)) for _, bets in streets)
        return sum(put, Counter()) - Counter(self._returned)


def _street(bets: Sequence[Bet]) -> Counter[str]:
    """Returns the chips every player put in on one street, antes included."""
    put: Counter[str] = Counter()
    raised: Counter[str] = Counter()
    for bet in bets:
        added = bet.added(raised[bet.name])
        put[bet.name] += added
        raised[bet.name] += added if bet.verb in _ON_STREET else 0
    return put
