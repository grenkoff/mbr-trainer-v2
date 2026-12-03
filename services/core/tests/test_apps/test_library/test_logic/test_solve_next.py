"""Tests of the use case that solves the queue one set-up at a time."""

from typing import Final, final

import attrs

from server.apps.library.logic.queue import Claim, Solved, UnsolvableSetupError
from server.apps.library.logic.usecases.solve_next import SolveNext

_BLINDS: Final = (600, 1200, 150)
_CLAIM: Final = Claim(
    job='job',
    stacks=(9000, 6000),
    blinds=_BLINDS,
    variant='hrc-nooc',
)
_SOLVED: Final = Solved(
    seats=(0, 1),
    keys=((0,),),
    plays=((1.0,),),
    gains=((4.5,),),
    folds=(4.0,),
)


@final
@attrs.define(slots=True)
class _Queue:
    """Queue that hands out its claims and writes down what happened."""

    claims: list[Claim]
    finished: list[tuple[Claim, Solved]] = attrs.Factory(list)
    failed: list[tuple[Claim, str]] = attrs.Factory(list)

    def claim(self) -> tuple[Claim, ...]:
        """Hands out the next claim, or nothing."""
        return (self.claims.pop(0),) if self.claims else ()

    def finish(self, claim: Claim, solved: Solved) -> None:
        """Writes down a solution."""
        self.finished.append((claim, solved))

    def fail(self, claim: Claim, reason: str) -> None:
        """Writes down a failure."""
        self.failed.append((claim, reason))


@final
@attrs.define(slots=True, frozen=True)
class _Engine:
    """Engine that solves every set-up the same way, or refuses all."""

    refused: bool = False

    def solve(self, claim: Claim) -> Solved:
        """Returns the same solution, or refuses."""
        if self.refused:
            raise UnsolvableSetupError(claim.job)
        return _SOLVED


def test_empty_queue_has_nothing_to_solve() -> None:
    queue = _Queue([])

    assert not SolveNext(queue, _Engine()).deliver()


def test_oldest_set_up_is_solved_and_kept() -> None:
    queue = _Queue([_CLAIM])

    delivered = SolveNext(queue, _Engine()).deliver()

    assert delivered
    assert queue.finished == [(_CLAIM, _SOLVED)]


def test_refused_set_up_is_marked_failed() -> None:
    queue = _Queue([_CLAIM])

    SolveNext(queue, _Engine(refused=True)).deliver()

    assert queue.failed == [(_CLAIM, 'job')]
