"""Objects of histories, built for the composition root."""

from typing import Final

import punq

from server.apps.histories.infra.histories import StoredHistories
from server.apps.histories.infra.overview import StoredOverview
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.apps.histories.logic.usecases.show_uploads import ShowUploads
from server.common.outbox.outbox import StoredOutbox

_LATEST_UPLOADS: Final = 30


def inject(container: punq.Container) -> None:
    """Registers the use cases of histories."""
    stored = StoredHistories(StoredOutbox())
    container.register(ImportUpload, instance=ImportUpload(stored))
    container.register(
        ShowUploads,
        instance=ShowUploads(StoredOverview(), _LATEST_UPLOADS),
    )
