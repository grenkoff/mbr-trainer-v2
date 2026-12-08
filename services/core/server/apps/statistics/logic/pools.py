"""Hands of a stage, a position and a bucket of stacks, counted together."""

from collections import Counter
from typing import Protocol, final

import attrs


class Hands(Protocol):
    """Hands of a stage, a position and a stack, counted."""

    @property
    def final(self) -> bool:
        """Tells whether the hands are of the final table."""

    @property
    def position(self) -> str:
        """Returns the position of the hands."""

    @property
    def depth(self) -> float:
        """Returns the stack of the hands in bb."""

    def counts(self) -> Counter[str]:
        """Returns the counts of the hands."""


@final
@attrs.define(slots=True, frozen=True)
class Pool:
    """Hands of one stage, position and bucket of stacks, counted together."""

    final: bool
    position: str
    depth: float
    counted: Counter[str]

    def counts(self) -> Counter[str]:
        """Returns the counts of the hands of the pool."""
        return self.counted
