"""Tests of the marks of who covers whom."""

import pytest

from server.apps.trainer.views.felt import Cover


@pytest.mark.parametrize(
    ('index', 'mark'),
    [
        (0, 'покрываете'),
        (1, ''),
        (2, 'покрываете'),
        (3, 'покрывает вас'),
    ],
)
def test_seats_are_marked_by_who_covers_whom(index: int, mark: str) -> None:
    assert Cover((4000, 6000, 6000, 6001), 1).mark(index) == mark
