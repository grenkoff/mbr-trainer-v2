"""Totals of the database of the histories module."""

from typing import final

import attrs
from django.db.models import Max, Min

from server.apps.histories import models
from server.apps.histories.logic.overview import Overview, UploadRow


@final
@attrs.define(slots=True, frozen=True)
class StoredOverview:
    """Totals and latest uploads read from the tables of histories."""

    def overview(self, latest: int) -> Overview:
        """Returns the totals and the latest uploads, at most so many."""
        played = models.Hand.objects.aggregate(
            first=Min('played_at'),
            last=Max('played_at'),
        )
        uploads = models.Upload.objects.order_by('-uploaded_at')[:latest]
        return Overview(
            tournaments=models.Tournament.objects.count(),
            summaries=models.Summary.objects.count(),
            hands=models.Hand.objects.count(),
            setups=models.Setup.objects.count(),
            played=tuple(
                moment
                for moment in (played['first'], played['last'])
                if moment is not None
            ),
            uploads=tuple(
                UploadRow(
                    name=upload.name,
                    uploaded_at=upload.uploaded_at,
                    hands=upload.hands,
                    summaries=upload.summaries,
                )
                for upload in uploads
            ),
        )
