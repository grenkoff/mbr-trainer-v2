"""Shoves before Hero, weighed by equilibrium play."""

import math
from collections.abc import Mapping
from typing import Final, final

import attrs

from server.apps.trainer.logic.hands import WEIGHTS
from server.apps.trainer.logic.solving import Decision

type Key = tuple[int, ...]

_COMBOS: Final = sum(WEIGHTS)


@final
@attrs.define(slots=True, frozen=True)
class Lines:
    """Shoves before Hero, weighed by how often equilibrium play takes each."""

    _decisions: Mapping[Key, Decision]

    def weights(self, hero: int) -> tuple[float, ...]:
        """Returns, for every player before Hero, how often only he shoves."""
        return tuple(self._line(shover, hero) for shover in range(hero))

    def _line(self, shover: int, hero: int) -> float:
        """Returns how often the players before fold, he shoves and nobody calls."""
        openers = range(shover)
        before = math.prod(self._folds((opener,)) for opener in openers)
        callers = range(shover + 1, hero)
        calls = math.prod(self._folds((shover, caller)) for caller in callers)
        return before * self._share((shover,)) * calls

    def _folds(self, key: Key) -> float:
        """Returns the share of the combos folded at a decision."""
        return 1 - self._share(key)

    def _share(self, key: Key) -> float:
        """Returns the share of the combos played at a decision."""
        pairs = zip(self._decisions[key].plays, WEIGHTS, strict=True)
        played = sum(play * weight for play, weight in pairs)
        return played / _COMBOS
