"""Models of the trainer, built for the composition root."""

import functools
from collections.abc import Mapping
from pathlib import Path

from django.conf import settings

from server.apps.library.infra.engine import OutcomeFiles
from server.apps.trainer.infra.models import Catalog, Overcalls, Shoves
from server.apps.trainer.logic.solving import Model


def models() -> dict[bool, Mapping[str, Model]]:
    """Returns the models by whether they solve overcalls, the tables read once."""
    catalog = Catalog(settings.SOLVER_PAYOUTS, settings.SOLVER_BOUNTY)
    tables = functools.cache(OutcomeFiles(Path(settings.SOLVER_OUTCOMES)).tables)
    return {
        False: catalog.models(Shoves()),
        True: catalog.models(Overcalls(tables)),
    }
