"""Tests of the models of the trainer that solve overcalls."""

from pathlib import Path
from typing import Final

import pytest
from django.conf import settings

from server.apps.library.infra.engine import OutcomeFiles
from server.apps.trainer.infra.models import NextHand, Overcalls, PushFold
from server.apps.trainer.logic.solving import Model
from server.apps.trainer.logic.stacks import Table

_PAYOUTS: Final = (4.0, 3.0, 2.0)
_TABLE: Final = Table(9, 150, 300, 60, (4500, 6000, 7500))


def _overcalls() -> Overcalls:
    """Returns overcalls by the outcome tables of the image."""
    return Overcalls(OutcomeFiles(Path(settings.SOLVER_OUTCOMES)).tables)


def test_push_fold_solves_overcalls_when_asked() -> None:
    model = PushFold(_PAYOUTS, (0.945, True), _overcalls())

    keys = {decision.key for decision in model.solve(_TABLE).decisions}

    assert (0, 1, 2) in keys


@pytest.mark.timeout(60)
def test_hrc_solves_overcalls_when_asked() -> None:
    model: Model = NextHand(_PAYOUTS, (0.945, True), _overcalls())

    keys = {decision.key for decision in model.solve(_TABLE).decisions}

    assert (0, 1, 2) in keys
