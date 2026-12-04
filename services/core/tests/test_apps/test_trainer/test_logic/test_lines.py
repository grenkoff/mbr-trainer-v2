"""Tests of the lines before Hero, weighed by equilibrium play."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

import pytest

from server.apps.trainer.logic.lines import Key, Lines
from server.apps.trainer.logic.solving import Decision

_SHARES: Final = MappingProxyType({
    (0,): 0.5,
    (1,): 0.4,
    (2,): 0.7,
    (0, 1): 0.5,
    (0, 2): 0.2,
    (1, 2): 0.3,
    (0, 1, 2): 0.1,
})


def _decisions(shares: Mapping[Key, float]) -> dict[Key, Decision]:
    """Returns decisions that play every class as often as their share."""
    return {
        key: Decision(key, (share,) * 169, (1.0,) * 169, 0.5)
        for key, share in shares.items()
    }


def test_calls_weigh_shove_call_and_folds_behind() -> None:
    pairs, weights = Lines(_decisions(_SHARES)).calls(3)

    assert pairs == ((0, 1), (0, 2), (1, 2))
    assert weights == pytest.approx((0.225, 0.05, 0.06))
