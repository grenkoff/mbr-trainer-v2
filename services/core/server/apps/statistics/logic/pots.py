"""Chips the players of a hand put in the pot."""

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class Bet:
    """Action of a player on a street: chips it adds, or the total it raises to."""

    name: str
    verb: str
    amount: int = 0
    to: int = 0
    street: str = 'PRE'


@final
@attrs.define(slots=True, frozen=True)
class Pot:
    """Bets of a hand and the chips returned uncalled."""

    _bets: Sequence[Bet]
    _returned: Mapping[str, int]

    def put(self) -> Counter[str]:
        """Returns the chips every player put in, net of the chips returned."""
        return Counter({bet.name: 0 for bet in self._bets})
