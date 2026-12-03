"""Tests of the engines that solve the set-ups of every variant."""

from types import MappingProxyType
from typing import Final, final

import attrs
import pytest

from server.apps.library.logic.queue import Claim, Solved, UnsolvableSetupError
from server.apps.library.logic.variants import Variants

_STACKS: Final = (9000, 6000)
_BLINDS: Final = (600, 1200, 150)


@final
@attrs.define(slots=True, frozen=True)
class _Engine:
    """Engine whose solutions fold by a value of its own."""

    fold: float

    def solve(self, claim: Claim) -> Solved:
        """Returns a solution marked by the value of folding."""
        return Solved(
            seats=(0, 1),
            keys=(),
            plays=(),
            gains=(),
            folds=(self.fold,),
        )


_VARIANTS: Final = Variants(
    MappingProxyType({'hrc-nooc': _Engine(1.0), 'hrc': _Engine(2.0)}),
)


def _claim(variant: str) -> Claim:
    """Returns a heads-up claim of the variant."""
    return Claim(job='job', stacks=_STACKS, blinds=_BLINDS, variant=variant)


def test_claim_is_solved_by_its_variant() -> None:
    solved = _VARIANTS.solve(_claim('hrc'))

    assert solved.folds == (2.0,)


def test_variant_without_an_engine_is_refused() -> None:
    with pytest.raises(UnsolvableSetupError, match='icm'):
        _VARIANTS.solve(_claim('icm'))
