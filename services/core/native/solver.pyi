"""Push/fold at the final tables of Mystery Battle Royale, solved in Rust."""

from typing import final

type Decision = tuple[list[int], list[float], list[float], float]

@final
class FinalTable:
    """Adapter: a final table whose push/fold equilibrium Python asks for."""

    def __init__(
        self,
        stacks: list[float],
        posted: list[float],
        payouts: list[float],
        bounty: tuple[float, bool],
    ) -> None:
        """Keeps the table: chips, posts, prizes and the mean bounty with future ones."""

    def __call__(self, forced: bool) -> list[Decision]:
        """Returns the shoves, then the calls: key, play and gain per class, fold value."""
