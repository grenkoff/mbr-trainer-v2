"""Chip EV model of the Rust extension module, as the leaks solve with it."""

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, Final, final

import attrs
from solver import FinalTable

from server.apps.statistics.logic.charting import Deal
from server.apps.statistics.logic.decisions import Choice, Plan

if TYPE_CHECKING:
    from solver import Decision

_WINNER_TAKES_ALL: Final = (1.0,)
_NO_BOUNTY: Final = (0, False)


@final
@attrs.define(slots=True, frozen=True)
class SolverChips:
    """Adapter: push/fold of the extension `solver` with one prize, values in bb."""

    _threads: int

    def plans(self, deals: Sequence[Deal]) -> tuple[tuple[Plan, ...], ...]:
        """Returns the solution of every deal, or nothing for one it cannot solve."""
        with ThreadPoolExecutor(self._threads) as pool:
            return tuple(pool.map(_plan, deals))


def _plan(deal: Deal) -> tuple[Plan, ...]:
    """Returns the solution of a deal, or nothing when a player is all-in posting."""
    stacks = [stack for _, stack in deal.table.seats]
    posted = _posted(deal)
    if _forced(stacks, posted):
        return ()
    answers = FinalTable(stacks, posted, _WINNER_TAKES_ALL, _NO_BOUNTY)()
    scale = sum(stacks) / deal.table.big_blind
    return (_solved(answers, len(stacks), scale),)


def _solved(answers: Sequence[Decision], players: int, scale: float) -> Plan:
    """Returns the decisions of the extension as a plan, values scaled to bb."""
    choices = tuple(_choice(answer, scale) for answer in answers)
    return Plan(tuple(range(players)), choices, forced=False)


def _posted(deal: Deal) -> list[int]:
    """Returns what every player posts: the ante, and the blinds last."""
    posted = [deal.ante for _ in deal.table.seats]
    posted[-2] += deal.small_blind
    posted[-1] += deal.table.big_blind
    return posted


def _forced(stacks: Sequence[int], posted: Sequence[int]) -> bool:
    """Tells whether a player goes all-in by posting."""
    pairs = zip(posted, stacks, strict=True)
    return any(post >= stack for post, stack in pairs)


def _choice(answer: Decision, scale: float) -> Choice:
    """Returns a decision of the extension with its values scaled to bb."""
    key, plays, gains, fold = answer
    return Choice(
        tuple(key),
        tuple(plays),
        tuple(gain * scale for gain in gains),
        fold * scale,
    )
