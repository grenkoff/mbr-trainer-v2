"""Interfaces and value objects of the queue of set-ups to solve."""

from typing import Protocol, final

import attrs


@final
class UnsolvableSetupError(ValueError):
    """Raised when the model cannot take a set-up."""

    __slots__ = ()


@final
@attrs.define(slots=True, frozen=True)
class Claim:
    """Set-up taken from the queue to solve: stacks in preflop order, blinds, variant."""

    job: str
    stacks: tuple[int, ...]
    blinds: tuple[int, int, int]
    variant: str


@final
@attrs.define(slots=True, frozen=True)
class Solved:
    """Solution of a set-up: seats in the order of the solver and its decisions."""

    seats: tuple[int, ...]
    keys: tuple[tuple[int, ...], ...]
    plays: tuple[tuple[float, ...], ...]
    gains: tuple[tuple[float, ...], ...]
    folds: tuple[float, ...]


class Queue(Protocol):
    """Set-ups waiting for their solutions."""

    def claim(self) -> tuple[Claim, ...]:
        """Takes the oldest set-up waiting, or nothing when none waits."""

    def finish(self, claim: Claim, solved: Solved) -> None:
        """Keeps the solution of a claimed set-up."""

    def fail(self, claim: Claim, reason: str) -> None:
        """Marks a claimed set-up as one the model cannot take."""


class Engine(Protocol):
    """Model that solves set-ups."""

    def solve(self, claim: Claim) -> Solved:
        """Returns the solution, or raises UnsolvableSetupError."""
