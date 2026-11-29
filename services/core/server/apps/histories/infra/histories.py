"""Hand histories kept in the database of the histories module."""

from collections.abc import Mapping
from typing import final
from uuid import UUID, uuid7

import attrs
from django.db import transaction

from server.apps.histories import models
from server.apps.histories.logic.batch import Batch, ImportReport, KeptHand
from server.apps.histories.public.events import HISTORIES_IMPORTED, HistoriesImported
from server.apps.histories.public.tournaments import Summary
from server.common.outbox.outbox import Outbox


@final
@attrs.define(slots=True, frozen=True)
class StoredHistories:
    """Uploads, tournaments and hands kept in the tables of histories."""

    _outbox: Outbox

    def uploaded(self, digest: str) -> bool:
        """Tells whether a file with the SHA-256 digest was uploaded before."""
        return models.Upload.objects.filter(sha256=digest).exists()

    def keep(self, batch: Batch) -> ImportReport:
        """Keeps what is new in the batch, its upload and its facts at once."""
        with transaction.atomic():
            tournaments = self._tournaments(batch)
            hands = self._hands(batch, tournaments.ids)
            summaries = self._summaries(batch.summaries, tournaments.ids)
            setups = tuple(setup for setup in batch.setups if setup.hand in hands)
            models.Upload.objects.create(
                name=batch.name,
                sha256=batch.digest,
                hands=len(hands),
                summaries=len(summaries),
            )
            self._outbox.add(
                HISTORIES_IMPORTED,
                HistoriesImported(
                    id=uuid7(),
                    tournaments=tuple(sorted({*hands.values(), *summaries})),
                    setups=setups,
                ),
            )
        return ImportReport(
            name=batch.name,
            files=batch.files,
            hands=len(hands),
            summaries=len(summaries),
            setups=len(setups),
            tournaments=tournaments.new,
        )

    def _tournaments(self, batch: Batch) -> KnownTournaments:
        """Returns the tournaments of the batch, adding those new to the module."""
        numbers = {kept.hand.tournament for kept in batch.hands} | {
            summary.tournament for summary in batch.summaries
        }
        known = set(
            models.Tournament.objects.filter(number__in=numbers).values_list(
                'number',
                flat=True,
            ),
        )
        models.Tournament.objects.bulk_create(
            models.Tournament(number=number) for number in numbers - known
        )
        ids = dict(
            models.Tournament.objects.filter(number__in=numbers).values_list(
                'number',
                'id',
            ),
        )
        return KnownTournaments(ids=ids, new=len(numbers - known))

    def _hands(self, batch: Batch, tournaments: Mapping[str, UUID]) -> dict[str, str]:
        """Keeps the hands new to the module; returns their tournaments by hand."""
        fresh: dict[str, KeptHand] = {each.hand.number: each for each in batch.hands}
        setups = {setup.hand for setup in batch.setups}
        known = set(
            models.Hand.objects.filter(number__in=fresh).values_list(
                'number',
                flat=True,
            ),
        )
        for number in known:
            fresh.pop(number)
        models.Hand.objects.bulk_create(
            models.Hand(
                number=each.hand.number,
                tournament_id=tournaments[each.hand.tournament],
                played_at=each.hand.played_at,
                final_stage=each.hand.final_stage,
                setup=each.hand.number in setups,
                raw=each.raw,
            )
            for each in fresh.values()
        )
        return {each.hand.number: each.hand.tournament for each in fresh.values()}

    def _summaries(
        self,
        summaries: tuple[Summary, ...],
        tournaments: Mapping[str, UUID],
    ) -> set[str]:
        """Keeps the first summary of every tournament; returns those kept now."""
        added = set()
        for summary in summaries:
            _, created = models.Summary.objects.get_or_create(
                tournament_id=tournaments[summary.tournament],
                defaults={
                    'buyin': summary.buyin,
                    'prize_part': summary.prize_part,
                    'rake': summary.rake,
                    'bounty_part': summary.bounty_part,
                    'place': summary.place,
                    'received': summary.received,
                },
            )
            if created:
                added.add(summary.tournament)
        return added


@final
@attrs.define(slots=True, frozen=True)
class KnownTournaments:
    """Tournaments of a batch by number, with how many were new."""

    ids: Mapping[str, UUID]
    new: int
