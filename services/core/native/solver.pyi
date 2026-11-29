"""Push/fold at the final tables of Mystery Battle Royale, solved in Rust."""

from collections.abc import Sequence
from typing import final

type Decision = tuple[list[int], list[float], list[float], float]

@final
class FinalTable:
    """Adapter: a final table whose push/fold equilibrium Python asks for."""

    def __init__(
        self,
        stacks: Sequence[float],
        posted: Sequence[float],
        payouts: Sequence[float],
        bounty: tuple[float, bool],
    ) -> None:
        """Keeps the chips, the posts, the prizes and the bounty of a table."""

    def __call__(self) -> list[Decision]:
        """Returns the shoves, then the calls, each with its values."""
