"""Sources of the stacks the trainer deals, built for the composition root."""

import random

from server.apps.trainer.infra.setups import StoredSetups
from server.apps.trainer.logic.dealing import Stacks
from server.apps.trainer.logic.history import HistoryStacks
from server.apps.trainer.logic.spots import HISTORY, RANDOM
from server.apps.trainer.logic.stacks import FINAL_STAGE, RandomStacks


def sources(odds: random.Random) -> dict[str, Stacks]:
    """Returns the random stacks and the stacks of final tables kept, by name."""
    return {
        RANDOM: RandomStacks(odds, FINAL_STAGE),
        HISTORY: HistoryStacks(StoredSetups(), odds),
    }
