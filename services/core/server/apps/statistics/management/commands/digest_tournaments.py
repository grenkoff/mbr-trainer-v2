"""Management command that sums up the tournaments waiting for the statistics."""

from typing import final, override

from django.core.management.base import BaseCommand

from server.common.di import HasContainer
from server.common.terminable import terminated


@final
class Command(HasContainer, BaseCommand):
    """Sums up the tournaments waiting until SIGTERM."""

    help = 'Sums up the tournaments waiting for the statistics, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Sums up tournaments until SIGTERM, then the ones left waiting, and stops."""
        with terminated():
            self.stdout.write('summing up the tournaments')
