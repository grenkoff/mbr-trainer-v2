"""Objects of the trainer, built for the composition root."""

import random

import punq
from django.conf import settings

from server.apps.trainer.infra.answers import StoredAnswers, WallClock
from server.apps.trainer.infra.deals import StoredDeals
from server.apps.trainer.infra.models import Catalog
from server.apps.trainer.logic.dealing import Dealer
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.stacks import FINAL_STAGE, RandomStacks
from server.apps.trainer.logic.rating import Ladder
from server.apps.trainer.logic.usecases.answer_spot import AnswerSpot
from server.apps.trainer.logic.usecases.deal_spot import DealSpot
from server.apps.trainer.logic.usecases.import_answers import ImportAnswers


def inject(container: punq.Container) -> None:
    """Registers the use cases of the trainer."""
    odds = random.SystemRandom()
    deals = StoredDeals()
    models = Catalog(settings.SOLVER_PAYOUTS, settings.SOLVER_BOUNTY).models()
    dealer = Dealer(odds, RandomStacks(odds, FINAL_STAGE), models, DIFFICULTIES)
    container.register(DealSpot, instance=DealSpot(dealer, deals))
    answers = StoredAnswers()
    container.register(AnswerSpot, instance=AnswerSpot(deals, answers, WallClock()))
    container.register(ImportAnswers, instance=ImportAnswers(answers, Ladder()))
