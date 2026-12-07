"""Management command that charts the push/fold of the tournaments waiting."""

from typing import final, override

from django.core.management.base import BaseCommand

from server.common.di import HasContainer
from server.common.terminable import terminated


@final
class Command(HasContainer, BaseCommand):
    """Charts the push/fold of the tournaments waiting until SIGTERM."""

    help = 'Charts the push/fold of the tournaments waiting, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Charts tournaments until SIGTERM, then the ones left waiting, and stops."""
        with terminated():
            self.stdout.write('charting the tournaments')
