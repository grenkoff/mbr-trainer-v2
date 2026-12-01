"""Returns of tournaments without the luck, and the final tables reached."""

from typing import final

import attrs


@final
@attrs.define(slots=True, frozen=True)
class Returns:
    """Mean return with its error: mean bounties, all-ins at EV, without luck."""

    mean: tuple[float, ...] = ()
    expected: tuple[float, ...] = ()
    luckless: tuple[float, ...] = ()


type Curve = tuple[float, ...]


@final
@attrs.define(slots=True, frozen=True)
class Curves:
    """Buy-ins and Rush chips won so far, from zero, tournament by tournament."""

    money: tuple[Curve, ...] = ()
    rush: tuple[Curve, ...] = ()


@final
@attrs.define(slots=True, frozen=True)
class Finals:
    """Mean money at the start of a final table and luck of its all-ins, by whose."""

    start: float = 0
    luck_mine: float = 0
    luck_others: float = 0
