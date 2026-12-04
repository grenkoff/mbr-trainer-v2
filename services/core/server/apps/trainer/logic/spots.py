"""Settings of the trainer and the spots it deals."""

from types import MappingProxyType
from typing import Final, final

import attrs

from server.apps.trainer.logic.solving import Decision
from server.apps.trainer.logic.stacks import Table

POSITIONS: Final = ('UTG', 'UTG1', 'UTG2', 'LJ', 'HJ', 'CO', 'BTN', 'SB', 'BB')
ANY: Final = 'any'
OPEN: Final = 'open'
CALL: Final = 'call'
OVERCALL: Final = 'overcall'
RANDOM: Final = 'random'
HISTORY: Final = 'history'
_SHORTEST: Final = 1.5
_BEHIND: Final = MappingProxyType({CALL: 1, OVERCALL: 2})


@final
@attrs.define(slots=True, frozen=True)
class Seat:
    """Hero's seat in preflop order and the decision he faces there."""

    index: int
    kind: str

    def fits(self, players: int) -> bool:
        """Tells whether the seat can face its decision: open before the big blind."""
        if self.kind == OPEN:
            return self.index < players - 1
        return self.index >= _BEHIND[self.kind]


@final
@attrs.define(slots=True, frozen=True)
class Settings:
    """Settings of a deal: players, Hero's seat and decision, depth, hands, model."""

    players: int
    position: str
    kind: str
    depths: tuple[float, float]
    difficulty: str
    model: str
    stacks: str = RANDOM
    overcalls: bool = False

    def seats(self) -> tuple[Seat, ...]:
        """Returns the seats of Hero with the decisions they can face."""
        kinds = self._kinds()
        seats = (Seat(index, kind) for index in self._indexes() for kind in kinds)
        return tuple(seat for seat in seats if seat.fits(self.players))

    def bounds(self) -> tuple[float, float]:
        """Returns Hero's depths in bb, the shortest stack being 1.5 bb."""
        low, high = self.depths
        return max(low, _SHORTEST), high

    def _kinds(self) -> tuple[str, ...]:
        """Returns the decisions asked for, overcalls only when they are on."""
        kinds = (OPEN, CALL, OVERCALL) if self.kind == ANY else (self.kind,)
        return tuple(kind for kind in kinds if self.overcalls or kind != OVERCALL)

    def _indexes(self) -> tuple[int, ...]:
        """Returns the seats of the position asked for, or every seat."""
        names = POSITIONS[-self.players :]
        chosen = enumerate(names)
        return tuple(index for index, name in chosen if self._wanted(name))

    def _wanted(self, name: str) -> bool:
        """Tells whether Hero may sit at the position of the name."""
        return self.position in {ANY, name}


@final
@attrs.define(slots=True, frozen=True)
class Spot:
    """Hero's push/fold decision with its line, his hand and the solution."""

    table: Table
    seat: Seat
    shover: tuple[int, ...]
    hand: int
    cards: str
    decision: Decision

    def position(self) -> str:
        """Returns Hero's position."""
        return POSITIONS[-len(self.table.stacks) :][self.seat.index]
