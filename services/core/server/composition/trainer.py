"""Objects of the trainer, built for the composition root."""

import random

import punq
from django.conf import settings

from server.apps.trainer.infra.answers import RatedAnswers, StoredAnswers, WallClock
from server.apps.trainer.infra.deals import StoredDeals
from server.apps.trainer.infra.models import Catalog
from server.apps.trainer.logic.dealing import Dealer
from server.apps.trainer.logic.difficulty import DIFFICULTIES
from server.apps.trainer.logic.rating import Ladder
from server.apps.trainer.logic.stacks import FINAL_STAGE, RandomStacks
from server.apps.trainer.logic.usecases import (
    answer_spot,
    deal_spot,
    import_answers,
    show_board,
    show_journal,
)


def inject(container: punq.Container) -> None:
    """Registers the use cases of the trainer."""
    odds = random.SystemRandom()
    deals = StoredDeals()
    models = Catalog(settings.SOLVER_PAYOUTS, settings.SOLVER_BOUNTY).models()
    dealer = Dealer(odds, RandomStacks(odds, FINAL_STAGE), models, DIFFICULTIES)
    container.register(
        deal_spot.DealSpot,
        instance=deal_spot.DealSpot(dealer, deals),
    )
    answers = StoredAnswers()
    container.register(
        answer_spot.AnswerSpot,
        instance=answer_spot.AnswerSpot(deals, answers, WallClock()),
    )
    container.register(
        show_board.ShowBoard,
        instance=show_board.ShowBoard(answers),
    )
    container.register(
        show_journal.ShowJournal,
        instance=show_journal.ShowJournal(RatedAnswers(), WallClock()),
    )
    container.register(
        show_journal.ClearAnswers,
        instance=show_journal.ClearAnswers(RatedAnswers()),
    )
    container.register(
        import_answers.ImportAnswers,
        instance=import_answers.ImportAnswers(answers, Ladder()),
    )
