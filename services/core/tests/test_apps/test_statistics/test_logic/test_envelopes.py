"""Tests of the envelopes of the mystery bounties."""

from typing import Final

import pytest

from server.apps.statistics.logic.envelopes import Envelopes

_HALF: Final = 0.3370446
_QUARTER: Final = 0.2839108
_THREE_QUARTERS: Final = 0.23


def test_bounties_are_as_likely_as_envelopes() -> None:
    envelopes = Envelopes()

    assert envelopes.likelihood(0.5, [1]) == pytest.approx(_HALF)
    assert envelopes.likelihood(0.25, [0.5]) == pytest.approx(_HALF)
    assert not envelopes.likelihood(0.3, [1])
    assert envelopes.likelihood(1, [1, 1]) == pytest.approx(
        _HALF**2 + 2 * _QUARTER * _THREE_QUARTERS,
    )


@pytest.mark.parametrize(
    ('bounties', 'paid'),
    [(1, (1,)), (0.75, ())],
)
def test_paid_knockouts_are_the_most_likely(
    bounties: float,
    paid: tuple[float, ...],
) -> None:
    assert Envelopes().paid(bounties, [1], [1, 1]) == paid
