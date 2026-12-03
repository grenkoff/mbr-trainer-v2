"""Queue of set-ups kept in the database of library."""

from array import array
from typing import Final, final
from uuid import uuid7

import attrs
from django.db import transaction
from django.db.models import Case, Value, When
from django.utils import timezone

from server.apps.library import models
from server.apps.library.infra.setups import WITH_OVERCALLS
from server.apps.library.logic.queue import Claim, Solved
from server.apps.library.public.events import SETUP_SOLVED, SetupSolved
from server.common.outbox.outbox import Outbox

_FLOATS: Final = 'f'
_LATER: Final = Case(
    When(variant=WITH_OVERCALLS, then=Value(1)),
    default=Value(0),
)


@final
@attrs.define(slots=True, frozen=True)
class StoredQueue:
    """Jobs, set-ups and solutions kept in the tables of library."""

    _outbox: Outbox

    def claim(self) -> tuple[Claim, ...]:
        """Takes the oldest set-up on the smallest table, overcalls last, or nothing."""
        with transaction.atomic():
            waiting = (
                models.SolveJob.objects
                .select_for_update(skip_locked=True)
                .select_related('setup')
                .filter(status='queued')
                .order_by(_LATER, 'setup__players', 'id')
            )
            claims = []
            for job in waiting[:1]:
                job.status = 'running'
                job.started_at = timezone.now()
                job.save(update_fields=('status', 'started_at'))
                setup = job.setup
                claims.append(
                    Claim(
                        job=str(job.id),
                        stacks=tuple(setup.stacks),
                        blinds=(setup.small_blind, setup.big_blind, setup.ante),
                        variant=job.variant,
                    ),
                )
        return tuple(claims)

    def empty(self) -> bool:
        """Tells whether no set-up waits to be claimed."""
        return not models.SolveJob.objects.filter(status='queued').exists()

    def requeue(self) -> None:
        """Puts the set-ups a stopped worker left half solved back into the queue."""
        models.SolveJob.objects.filter(status='running').update(status='queued')

    def finish(self, claim: Claim, solved: Solved) -> None:
        """Keeps the solution of a claimed set-up and tells other modules."""
        with transaction.atomic():
            job = models.SolveJob.objects.select_related('setup').get(pk=claim.job)
            models.Solution.objects.create(
                setup=job.setup,
                variant=job.variant,
                seats=list(solved.seats),
                keys=[list(key) for key in solved.keys],
                folds=list(solved.folds),
                plays=_packed(solved.plays),
                gains=_packed(solved.gains),
            )
            self._ended(job, 'done', '')
            self._outbox.add(
                SETUP_SOLVED,
                SetupSolved(
                    id=uuid7(),
                    hand=job.setup.hand,
                    tournament=job.setup.tournament,
                    variant=job.variant,
                ),
            )

    def fail(self, claim: Claim, reason: str) -> None:
        """Marks a claimed set-up as one the model cannot take."""
        self._ended(models.SolveJob.objects.get(pk=claim.job), 'failed', reason)

    def _ended(self, job: models.SolveJob, status: str, reason: str) -> None:
        """Ends a job with its status, the reason of a failure and its time."""
        job.status = status
        job.error = reason
        job.seconds = (timezone.now() - job.started_at).total_seconds()
        job.save(update_fields=('status', 'error', 'seconds'))


def _packed(rows: tuple[tuple[float, ...], ...]) -> bytes:
    """Returns rows of numbers as one run of 32-bit floats."""
    return array(_FLOATS, [number for row in rows for number in row]).tobytes()
