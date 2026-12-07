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
_NO_BOUNTY: Final = (0.0, False)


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
    posted = [deal.ante for _ in stacks]
    posted[-2] += deal.small_blind
    posted[-1] += deal.table.big_blind
    if any(post >= stack for post, stack in zip(posted, stacks, strict=True)):
        return ()
    answers = FinalTable(stacks, posted, _WINNER_TAKES_ALL, _NO_BOUNTY)()
    scale = sum(stacks) / deal.table.big_blind
    choices = tuple(_choice(answer, scale) for answer in answers)
    return (Plan(tuple(range(len(stacks))), choices, forced=False),)


def _choice(answer: Decision, scale: float) -> Choice:
    """Returns a decision of the extension with its values scaled to bb."""
    key, plays, gains, fold = answer
    return Choice(
        tuple(key),
        tuple(plays),
        tuple(gain * scale for gain in gains),
        fold * scale,
    )
