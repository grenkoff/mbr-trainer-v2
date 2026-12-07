"""Tests of the buy-in read from the header of a hand."""

from decimal import Decimal

import pytest

from server.apps.histories.logic.hand_text import HandText
from tests.test_apps.test_histories.samples import FINAL_TABLE


@pytest.mark.parametrize(
    ('text', 'buyin'),
    [
        (FINAL_TABLE, Decimal(25)),
        (FINAL_TABLE.replace('$25', '$1.50'), Decimal('1.5')),
        (FINAL_TABLE.replace(' $25', ''), Decimal(0)),
    ],
)
def test_hand_text_reads_the_buyin(text: str, buyin: Decimal) -> None:
    assert HandText(text).hand().buyin == buyin
