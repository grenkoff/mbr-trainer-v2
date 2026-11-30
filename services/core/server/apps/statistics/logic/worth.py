"""Money of a player at the final table, in buy-ins."""

from collections.abc import Mapping
from typing import final

import attrs

from server.apps.statistics.logic.allin import Outcome


@final
@attrs.define(slots=True, frozen=True)
class Worth:
    """Prizes of the paid places and the mean bounty, in buy-ins."""

    _prizes: tuple[float, ...] = (4, 3, 2)
    _bounty: float = 0.945

    def money(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the prize a player expects, his bounties to come and those won."""
        alive = outcome.alive()
        prize = (
            self._harville(name, alive, 0)
            if name in alive
            else self._dead(name, before, outcome)
        )
        return prize + self._bounties(name, alive, outcome)

    def _harville(self, name: str, alive: Mapping[str, float], place: int) -> float:
        """Returns the prize a player with chips expects from a place on."""
        if place >= len(self._prizes):
            return 0
        total = sum(alive.values())
        deeper = place + 1
        rest = sum(
            chips / total * self._harville(name, _without(alive, other), deeper)
            for other, chips in alive.items()
            if other != name
        )
        return alive[name] / total * self._prizes[place] + rest

    def _dead(self, name: str, before: Mapping[str, int], outcome: Outcome) -> float:
        """Returns the prize of a busted player, the deeper ones placed higher."""
        alive = len(outcome.alive())
        busted = sorted(
            (
                other
                for other, chips in outcome.stacks.items()
                if chips <= 0 < before[other]
            ),
            key=before.__getitem__,
            reverse=True,
        )
        place = alive + busted.index(name)
        return self._prizes[place] if place < len(self._prizes) else 0

    def _bounties(
        self,
        name: str,
        alive: Mapping[str, float],
        outcome: Outcome,
    ) -> float:
        """Returns the bounties to come by the chips held and those won in the hand."""
        share = alive.get(name, 0) / sum(alive.values())
        won = sum(
            part
            for shares in outcome.knockouts.values()
            for winner, part in shares
            if winner == name
        )
        return ((len(alive) - 1) * share + won) * self._bounty


def _without(alive: Mapping[str, float], gone: str) -> dict[str, float]:
    """Returns the players with chips but one."""
    return {name: chips for name, chips in alive.items() if name != gone}
