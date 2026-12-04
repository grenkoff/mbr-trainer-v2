"""Push/fold at the final tables of Mystery Battle Royale, solved in Rust."""

from collections.abc import Sequence
from typing import final

type Decision = tuple[list[int], list[float], list[float], float]
type Outcome = tuple[list[int], float]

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
        """Returns the shoves, the calls, then the overcalls, each with its values."""

@final
class HrcTable:
    """Adapter: a final table of the HRC model by its stacks before posting."""

    def __init__(
        self,
        stacks: Sequence[float],
        blinds: tuple[float, float, float],
        payouts: Sequence[float],
        bounty: tuple[float, bool],
    ) -> None:
        """Keeps the stacks in preflop order, the blinds, the prizes and the bounty."""

    def __call__(self) -> tuple[list[int], list[Decision]]:
        """Returns the preflop seats in the order of the solver, and the decisions."""

@final
class Showdown:
    """Adapter: shown hands that Python runs out over the boards still to come."""

    def __init__(
        self,
        holes: Sequence[tuple[str, str]],
        board: Sequence[str],
    ) -> None:
        """Keeps two cards of every player and the board dealt so far."""

    def __call__(self) -> list[Outcome]:
        """Returns how many players beat each one, with the probability, per outcome."""

@final
class Outcomes:
    """Adapter: the outcome tables of 3-way all-ins that Python writes down."""

    def __init__(self, samples: int, seed: int, threads: int) -> None:
        """Keeps the run-outs of every three classes, the seed and the threads."""

    def __call__(self) -> tuple[bytes, bytes]:
        """Returns the orders and the ties as float64 numbers in bytes."""

    def dead(self) -> tuple[bytes, bytes]:
        """Returns what a dead card of every rank changes in heads-up equities and ties."""

@final
class ThreeWay:
    """Adapter: the outcome tables of 3-way all-ins that Python reads from files."""

    def __init__(self, orders: bytes, ties: bytes) -> None:
        """Reads the orders and the ties, float32 numbers in bytes."""

@final
class OvercallTable:
    """Adapter: a final table where the players behind a call may overcall."""

    def __init__(self, table: FinalTable, tables: ThreeWay) -> None:
        """Keeps the table and the outcome tables of 3-way all-ins."""

    def __call__(self) -> list[Decision]:
        """Returns the shoves, the calls, then the overcalls, each with its values."""

@final
class OvercallHrcTable:
    """Adapter: a table of the HRC model where players may overcall, now and next."""

    def __init__(self, table: HrcTable, tables: ThreeWay) -> None:
        """Keeps the table and the outcome tables of 3-way all-ins."""

    def __call__(self) -> tuple[list[int], list[Decision]]:
        """Returns the preflop seats in the order of the solver, and the decisions."""
