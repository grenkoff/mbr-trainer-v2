"""A tournament uploaded to histories with its final-table shove solved in library."""

from typing import Final

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.logic.queue import Solved
from server.common.outbox.outbox import StoredOutbox
from tests.test_apps.test_histories.samples import HISTORY_FILE
from tests.test_apps.test_library.setups import queued

HAND: Final = 'BR1000000001'
_CLASSES: Final = range(169)


def solve_shove() -> None:
    """Uploads the hands and solves Hero's shove: every class worth 3.0, a fold 2.9."""
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    queued(HAND, (12500, 18000, 9350, 6150))
    plays = tuple(0.5 for _ in _CLASSES)
    gains = tuple(3.0 for _ in _CLASSES)
    solved = Solved(
        seats=(0, 1, 2, 3),
        keys=((1,),),
        plays=(plays,),
        gains=(gains,),
        folds=(2.9,),
    )
    queue = StoredQueue(StoredOutbox())
    queue.finish(queue.claim()[0], solved)
