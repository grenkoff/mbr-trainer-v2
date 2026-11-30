"""Preflop moves of Hero and two villains, for tests."""

from typing import Final

from server.apps.statistics.logic.preflop import KEYS, Move, Seen

FOLD: Final = 'fold'
CHECK: Final = 'check'
CALL: Final = 'call'
RAISE: Final = 'raise'
HANDS: Final = KEYS[0]
VPIP: Final = KEYS[1]
PFR: Final = KEYS[2]
RFI_OPP: Final = KEYS[3]
RFI: Final = KEYS[4]
OPEN_SHOVE: Final = KEYS[5]
LIMP: Final = KEYS[6]
THREEBET_OPP: Final = KEYS[7]
THREEBET: Final = KEYS[8]
VS_SHOVE_OPP: Final = KEYS[9]
VS_SHOVE_CALL: Final = KEYS[10]


def hero(verb: str, *, all_in: bool = False) -> Move:
    """Returns a move of Hero."""
    return Move('Hero', verb, all_in)


def villain(verb: str, *, all_in: bool = False) -> Move:
    """Returns a move of the first villain."""
    return Move('v1', verb, all_in)


def other(verb: str) -> Move:
    """Returns a move of the second villain, never all-in."""
    return Move('v2', verb, all_in=False)


def taken(position: str, *moves: Move) -> frozenset[str]:
    """Returns what a hand Hero played at a position counts once each."""
    counts = Seen(final=False, position=position, depth=12, moves=moves).counts()
    return frozenset(key for key, count in counts.items() if count)


def hand(*moved: Move) -> Seen:
    """Returns a Rush hand Hero played in the cutoff with the moves given."""
    return Seen(final=False, position='CO', depth=12, moves=moved)
