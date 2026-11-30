"""Hero's preflop play in one hand, counted as the old statistics did."""

from collections import Counter
from typing import Final, final

import attrs

HERO: Final = 'Hero'
KEYS: Final = (
    'hands',
    'vpip',
    'pfr',
    'rfi_opp',
    'rfi',
    'open_shove',
    'limp',
    'threebet_opp',
    'threebet',
    'vs_shove_opp',
    'vs_shove_call',
)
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

    def counts(self) -> Counter[str]:
        """Returns the counts of the hand: dealt, VPIP, PFR and the chances taken."""
        return Counter()
