"""Objects of the trainer, built for the composition root."""

import random
from types import MappingProxyType

import punq
from django.conf import settings

from server.apps.trainer.infra.deals import StoredDeals
from server.apps.trainer.infra.models import NextHand, PushFold
from server.apps.trainer.logic.dealing import Dealer
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.solving import Model
from server.apps.trainer.logic.stacks import FINAL_STAGE, RandomStacks
from server.apps.trainer.logic.usecases.answer_spot import AnswerSpot
from server.apps.trainer.logic.usecases.deal_spot import DealSpot


def inject(container: punq.Container) -> None:
    """Registers the use cases of the trainer."""
    odds = random.SystemRandom()
    deals = StoredDeals()
    dealer = Dealer(odds, RandomStacks(odds, FINAL_STAGE), _models(), DIFFICULTIES)
    container.register(DealSpot, instance=DealSpot(dealer, deals))
    container.register(AnswerSpot, instance=AnswerSpot(deals))


def _models() -> MappingProxyType[str, Model]:
    """Returns the models of the trainer by their names."""
    payouts = settings.SOLVER_PAYOUTS
    bounty = settings.SOLVER_BOUNTY
    return MappingProxyType({
        'hrc': NextHand(payouts, (bounty, True)),
        'bounty': PushFold(payouts, (bounty, True)),
        'bounty-now': PushFold(payouts, (bounty, False)),
        'icm': PushFold(payouts, (0, False)),
    })
