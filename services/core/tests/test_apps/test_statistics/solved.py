"""A tournament uploaded to histories, finished or with its final-table hand solved."""

from typing import Final

from django.core.management import call_command

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.library.infra.queue import StoredQueue
from server.apps.library.logic.queue import Solved
from server.common.outbox.outbox import StoredOutbox
from tests.signals import Terminating
from tests.test_apps.test_histories.samples import HISTORY_FILE, SUMMARY
from tests.test_apps.test_library.setups import queued

HAND: Final = 'BR1000000001'
_CLASSES: Final = range(169)
_KEYS: Final = ((0,), (1,), (1, 2), (1, 3))


def solve_shove() -> None:
    """Uploads the hands and solves every line: each class worth 3.0, a fold 2.9."""
    ImportUpload(StoredHistories(StoredOutbox()))('hands.txt', HISTORY_FILE.encode())
    queued(HAND, (12500, 18000, 9350, 6150))
    plays = tuple(0.5 for _ in _CLASSES)
    gains = tuple(3.0 for _ in _CLASSES)
    solved = Solved(
        seats=(0, 1, 2, 3),
        keys=_KEYS,
        plays=tuple(plays for _ in _KEYS),
        gains=tuple(gains for _ in _KEYS),
        folds=tuple(2.9 for _ in _KEYS),
    )
    queue = StoredQueue(StoredOutbox())
    queue.finish(queue.claim()[0], solved)


def summed_up() -> None:
    """Relays the facts of the upload and sums up every tournament waiting."""
    call_command('relay_events', stdout=Terminating())
    call_command('digest_tournaments', stdout=Terminating())


def upload_finished() -> None:
    """Uploads the hands and the summary of a tournament."""
    imported = ImportUpload(StoredHistories(StoredOutbox()))
    imported('hands.txt', HISTORY_FILE.encode())
    imported('summary.txt', SUMMARY.encode())
