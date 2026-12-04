"""Tests of the models of the extension that solve the tables of the trainer."""

from typing import Final

import pytest

from server.apps.trainer.infra.models import Catalog, NextHand, PushFold, Shoves
from server.apps.trainer.logic.solving import Model
from server.apps.trainer.logic.stacks import Table

_PAYOUTS: Final = (4.0, 3.0, 2.0)
_LINES: Final = frozenset((
    (0,),
    (1,),
    (0, 1),
    (0, 2),
    (1, 2),
))
_TABLE: Final = Table(9, 150, 300, 60, (4500, 6000, 7500))
_SHOVES: Final = Shoves()
_MODELS: Final = (
    NextHand(_PAYOUTS, (0.945, True), _SHOVES),
    PushFold(_PAYOUTS, (0.945, True), _SHOVES),
    PushFold(_PAYOUTS, (0.945, False), _SHOVES),
    PushFold(_PAYOUTS, (0, False), _SHOVES),
)


@pytest.mark.parametrize('model', _MODELS)
def test_models_solve_every_line(model: Model) -> None:
    solved = model.solve(_TABLE)

    assert solved.seats == (0, 1, 2)
    keys = {decision.key for decision in solved.decisions}
    assert keys == _LINES
    assert all(len(decision.plays) == 169 for decision in solved.decisions)


def test_models_value_the_chips_their_own_way() -> None:
    folds = {
        tuple(round(decision.fold, 6) for decision in model.solve(_TABLE).decisions)
        for model in _MODELS
    }

    assert len(folds) == len(_MODELS)


def test_heads_up_blinds_are_posted_by_both() -> None:
    table = Table(9, 150, 300, 60, (9000, 9000))

    solved = PushFold(_PAYOUTS, (0, False), _SHOVES).solve(table)

    shove = next(decision for decision in solved.decisions if decision.key == (0,))
    assert shove.fold == pytest.approx(3 + 8790 / 18000)


def test_catalog_names_every_model() -> None:
    models = Catalog(_PAYOUTS, 0.9).models(_SHOVES)

    assert models == {
        'hrc': NextHand(_PAYOUTS, (0.9, True), _SHOVES),
        'bounty': PushFold(_PAYOUTS, (0.9, True), _SHOVES),
        'bounty-now': PushFold(_PAYOUTS, (0.9, False), _SHOVES),
        'icm': PushFold(_PAYOUTS, (0, False), _SHOVES),
    }
