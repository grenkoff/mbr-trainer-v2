"""Hand histories kept in the database of the histories module."""

from collections.abc import Mapping
from typing import final
from uuid import UUID, uuid7

import attrs
import msgspec
from django.db import transaction

from server.apps.histories import models
from server.apps.histories.logic.batch import Batch, ImportReport
from server.apps.histories.public.events import HISTORIES_IMPORTED, HistoriesImported
from server.apps.histories.public.setups import Setup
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
            setups = self._setups(batch.setups, hands)
            summaries = self._summaries(batch.summaries, tournaments.ids)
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
                    tournaments=tuple(
                        sorted({*tournaments.touched(hands), *summaries}),
                    ),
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
        known = models.Tournament.objects.filter(number__in=numbers)
        missing = numbers - {tournament.number for tournament in known}
        models.Tournament.objects.bulk_create(
            models.Tournament(number=number) for number in missing
        )
        ids = {
            tournament.number: tournament.id
            for tournament in models.Tournament.objects.filter(number__in=numbers)
        }
        return KnownTournaments(ids=ids, new=len(missing))

    def _hands(
        self,
        batch: Batch,
        tournaments: Mapping[str, UUID],
    ) -> dict[str, models.Hand]:
        """Keeps the hands new to the module and returns them by number."""
        fresh = {kept.hand.number: kept for kept in batch.hands}
        for known in models.Hand.objects.filter(number__in=fresh).only('number'):
            fresh.pop(known.number)
        created = models.Hand.objects.bulk_create(
            models.Hand(
                number=kept.hand.number,
                tournament_id=tournaments[kept.hand.tournament],
                played_at=kept.hand.played_at,
                final_stage=kept.hand.final_stage,
                raw=kept.raw,
                parsed=msgspec.msgpack.encode(kept.hand),
            )
            for kept in fresh.values()
        )
        return {stored.number: stored for stored in created}

    def _setups(
        self,
        setups: tuple[Setup, ...],
        hands: Mapping[str, models.Hand],
    ) -> tuple[Setup, ...]:
        """Keeps the set-ups of the new hands and returns them."""
        kept = tuple(setup for setup in setups if setup.hand in hands)
        models.Setup.objects.bulk_create(
            models.Setup(
                hand=hands[setup.hand],
                players=len(setup.stacks),
                level=setup.level,
                small_blind=setup.small_blind,
                big_blind=setup.big_blind,
                ante=setup.ante,
                stacks=list(setup.stacks),
                forced=setup.forced,
            )
            for setup in kept
        )
        return kept

    def _summaries(
        self,
        summaries: tuple[Summary, ...],
        tournaments: Mapping[str, UUID],
    ) -> set[str]:
        """Keeps the first summary of every tournament; returns those kept now."""
        first = {summary.tournament: summary for summary in reversed(summaries)}
        known = _summarized([tournaments[number] for number in first])
        fresh = [
            summary
            for number, summary in first.items()
            if tournaments[number] not in known
        ]
        models.Summary.objects.bulk_create(
            _stored(summary, tournaments[summary.tournament]) for summary in fresh
        )
        return {summary.tournament for summary in fresh}


def _summarized(tournaments: list[UUID]) -> set[UUID]:
    """Returns the tournaments among those given that already have a summary."""
    kept = models.Summary.objects.filter(tournament_id__in=tournaments)
    return set(kept.values_list('tournament_id', flat=True))


def _stored(summary: Summary, tournament: UUID) -> models.Summary:
    """Returns a summary as a row of the tournament it completes."""
    return models.Summary(
        tournament_id=tournament,
        buyin=summary.buyin,
        prize_part=summary.prize_part,
        rake=summary.rake,
        bounty_part=summary.bounty_part,
        place=summary.place,
        received=summary.received,
    )


@final
@attrs.define(slots=True, frozen=True)
class KnownTournaments:
    """Tournaments of a batch by number, with how many were new."""

    ids: Mapping[str, UUID]
    new: int

    def touched(self, hands: Mapping[str, models.Hand]) -> set[str]:
        """Returns the numbers of the tournaments of the hands."""
        numbers = {tournament: number for number, tournament in self.ids.items()}
        return {numbers[hand.tournament_id] for hand in hands.values()}
