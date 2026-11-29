"""Tests of the tournament summaries of GG."""

from decimal import Decimal

import pytest

from server.apps.histories.logic.summary_text import (
    SummaryText,
    UnreadableSummaryError,
)
from server.apps.histories.public.tournaments import Summary
from tests.test_apps.test_histories.samples import FINAL_TABLE, SUMMARY


def test_summary_text_reads_buy_in_place_and_prize() -> None:
    assert SummaryText('﻿{0}'.format(SUMMARY)).summary() == Summary(
        tournament='200000001',
        buyin=Decimal('25'),
        prize_part=Decimal('12.5'),
        rake=Decimal(2),
        bounty_part=Decimal('10.5'),
        place=2,
        received=Decimal('75.6'),
    )


@pytest.mark.parametrize(
    'text',
    ['', FINAL_TABLE, SUMMARY.replace('2nd : Hero', '2nd : Villain')],
)
def test_text_without_hero_place_is_not_a_summary(text: str) -> None:
    with pytest.raises(UnreadableSummaryError):
        SummaryText(text).summary()
