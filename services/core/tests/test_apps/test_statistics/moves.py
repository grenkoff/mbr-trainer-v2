"""Preflop moves of Hero and two villains, for tests."""

from typing import Final

from server.apps.statistics.logic.preflop import Move, Seen

FOLD: Final = 'fold'
CHECK: Final = 'check'
CALL: Final = 'call'
RAISE: Final = 'raise'
HANDS: Final = 'hands'
VPIP: Final = 'vpip'
PFR: Final = 'pfr'
RFI_OPP: Final = 'rfi_opp'
RFI: Final = 'rfi'
OPEN_SHOVE: Final = 'open_shove'
LIMP: Final = 'limp'
THREEBET_OPP: Final = 'threebet_opp'
THREEBET: Final = 'threebet'
VS_SHOVE_OPP: Final = 'vs_shove_opp'
VS_SHOVE_CALL: Final = 'vs_shove_call'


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
